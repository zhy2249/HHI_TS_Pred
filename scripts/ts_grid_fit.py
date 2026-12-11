#!/usr/bin/env python3
"""Solve a finite minimax problem in the retrained codec's actual fractional-price grid."""
import argparse,csv,gzip,json,math,re
from pathlib import Path

import numpy as np

from ts_r20_group_replay import ROOT
from ts_r20_results import write_csv,publish
from ts_r20_window import sha

OFFSETS=tuple(range(-511,512))
FAMILIES=('sig','greater')
TRAIN=('BasketballPass_s96_q27','BQSquare_s96_q27','PartyScene_s96_q27','Johnny_s192_q32')


def native_table():
    path=ROOT/'source/Lib/CommonLib/Contexts.cpp'
    s=path.read_text().split('const BinFracBits ProbModelTables::m_binFracBits[512] = {',1)[1].split('};',1)[0]
    values=np.array([(int(a),int(b)) for a,b in re.findall(r'\{\s*\{\s*(\d+)\s*,\s*(\d+)\s*\}\s*\}',s)],dtype=np.int64)
    if values.shape!=(512,2):raise ValueError('native probability table changed')
    return values


def penalty(d):
    word=2*abs(d)-int(d>0)
    return 2*((word+1).bit_length()-1)*32768


def candidates(backend,hist):
    indices=np.clip(np.arange(512)[None,:]+np.arange(-511,512)[:,None],0,511)
    return (hist[:,:,0]@backend[indices,0].T)+(hist[:,:,1]@backend[indices,1].T)


def load_panel(folder,points,identity,names,prices):
    meta={f"{v['sequence']}_s{v['start']}_q{v['qp']}":v for v in json.loads(identity.read_text())}
    actual={f"{v['sequence']}_s{v['start']}_q{v['qp']}":v for v in csv.DictReader(points.open()) if v['kind']=='both' and v['period']=='all'}
    hist=np.zeros((len(names),2,7,6,512,2),dtype=np.int64)
    bits=[]
    for k,name in enumerate(names):
        file=folder/name/'hist.csv.gz'
        if sha(file)!=meta[name]['template_hist']:raise ValueError('wrong training population')
        for row in csv.DictReader(gzip.open(file,'rt')):
            f,b,n,i,z,o=(int(x) for x in row.values())
            hist[k,f,b,n,i]=(z,o)
        if int(hist[k].sum())!=int(actual[name]['bins']) or int((hist[k]*prices).sum())!=int(actual[name]['anchor']):
            raise ValueError('histogram did not reproduce native anchor bits')
        bits.append(int(actual[name]['picture_bits']))
    return hist,bits


def choose(hist,prices,bits,parent):
    costs=candidates(prices,hist)
    common=math.prod(bits)
    weights=[common//n for n in bits]
    base=costs[:,parent+511]
    best=None;offset=parent
    for j,d in enumerate(OFFSETS):
        fee=penalty(d-parent)
        diff=[(int(costs[s,j]-base[s])+fee)*w for s,w in enumerate(weights)]
        key=(max(diff),sum(diff),abs(d-parent),d)
        if best is None or key<best:best,offset=key,d
    if any(int(costs[s,offset+511])+penalty(offset-parent)>int(base[s]) for s in range(len(bits))):
        raise ValueError('native price guarantee')
    return offset


def fit(hist,bits,prices,certificate=None):
    leaf=np.zeros((2,7,6),dtype=np.int64)
    coarse=leaf.copy();family=leaf.copy();nodes=[]
    def node(h,parent,f,b,n):
        offset=choose(h,prices,bits,parent)
        nodes.append(dict(family=f,coarse=b,nz=n,parent=parent,offset=offset))
        if certificate:
            certificate.write(f'node {f} {b} {n} {parent} {offset}\n')
            for a,j in np.argwhere(h.sum(axis=2)>0):
                z,o=h[a,j];certificate.write(f'h {a} {j} {z} {o}\n')
            certificate.write('end\n')
        return offset
    for f,coarse_count in enumerate((6,7)):
        parent=node(hist[:,f].sum(axis=(1,2)),0,f,-1,-1)
        family[f]=parent
        for b in range(coarse_count):
            shared=node(hist[:,f,b].sum(axis=1),parent,f,b,-1);coarse[f,b]=shared
            for n in range(6):
                leaf[f,b,n]=node(hist[:,f,b,n],shared,f,b,n)
    return {'family':family,'coarse':coarse,'local':leaf},nodes


def evaluate(hist,bits,prices,tables,names,split,omitted):
    rows=[]
    for model,table in tables.items():
        idx=np.clip(np.arange(512)[None,None,None,:]+table[:,:,:,None],0,511)
        costs=(hist*prices[idx]).sum(axis=(2,3,4,5))
        original=(hist*prices).sum(axis=(2,3,4,5))
        for i,name in enumerate(names):
            for f in (0,1,2):
                a=int(original[i].sum() if f==2 else original[i,f])
                t=int(costs[i].sum() if f==2 else costs[i,f])
                rows.append(dict(split=split,omitted=omitted,case=name,kind=('sig','greater','both')[f],model=model,
                                 anchor=a,test=t,picture_bits=bits[i],delta_pct=100*(t-a)/32768/bits[i]))
    return rows


def mean_ceiling(hist,bits,prices):
    # The mean maximum decomposes by cell. Minimum on the four materials is
    # bounded by this equal-weight mean even if other cells offset each other.
    den=math.prod(bits);weights=[den//b for b in bits]
    total=0;by_seq=[0]*len(bits)
    for f,b,n in np.ndindex(2,7,6):
        cost=candidates(prices,hist[:,f,b,n]);cost=cost-cost[:,511:512]
        all_scores=[sum(int(cost[s,j])*wi for s,wi in enumerate(weights)) for j in range(1023)]
        j=min(range(1023),key=lambda a:(all_scores[a],abs(a-511),a))
        total+=all_scores[j]
        for k in range(len(bits)):by_seq[k]+=int(cost[k,j])
    return dict(denominator=den*len(bits)*32768,numerator=-total,
        maximum_mean_saving_pct=-100*total/(den*len(bits)*32768),individual_delta_frac=by_seq)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',type=Path,required=True);parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--folder',type=Path,default=ROOT/'runs/ts_r28/dev_checked')
    parser.add_argument('--data',type=Path,default=ROOT/'docs/experiments/results/r28_template/development')
    args=parser.parse_args();w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    prices=native_table()
    h,b=load_panel(args.folder,args.data/'points.csv',args.data/'identity.json',TRAIN,prices)
    cert=w/'cert.txt';tmp=w/'cert.new'
    with tmp.open('w') as f:
        f.write('bits '+' '.join(map(str,b))+'\n')
        for j,(z,o) in enumerate(prices):f.write(f'price {j} {z} {o}\n')
        tables,nodes=fit(h,b,prices,f)
    if cert.exists() and sha(tmp)!=sha(cert):raise ValueError('frozen fit changed')
    tmp.replace(cert)
    publish(args.out/'mean_ceiling.json',json.dumps(mean_ceiling(h,b,prices),indent=2)+'\n')
    out={k:v.tolist() for k,v in tables.items()}
    publish(args.out/'frozen.json',json.dumps(out,separators=(',',':'))+'\n')
    write_csv(args.out/'nodes.csv',nodes)
    rows=evaluate(h,b,prices,tables,TRAIN,'development','')
    for i,name in enumerate(TRAIN):
        others=[j for j in range(len(TRAIN)) if j!=i]
        leave,_=fit(h[others],[b[j] for j in others],prices)
        rows.extend(evaluate(h[i:i+1],b[i:i+1],prices,leave,[name],'leave-one-sequence-out',name))
    write_csv(args.out/'training.csv',rows)
    publish(args.out/'identity.json',json.dumps(dict(train=TRAIN,picture_bits=b,certificate=sha(cert),
        data=sha(args.data/'identity.json'),price_table_source=sha(ROOT/'source/Lib/CommonLib/Contexts.cpp'),
        frozen=sha(args.out/'frozen.json'),nodes=len(nodes),offsets=1023),indent=2)+'\n')


if __name__=='__main__':main()
