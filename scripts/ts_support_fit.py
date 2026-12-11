#!/usr/bin/env python3
"""Fit decoder-causal support-extent evidence on frozen native fractional prices."""
import argparse,csv,gzip,json,math
from pathlib import Path
import numpy as np
from ts_grid_fit import TRAIN,native_table,penalty
from ts_r20_results import publish,write_csv
from ts_r20_window import ROOT,sha

COUNT=16
GRID=tuple(range(-255,256))
PENALTY={d:penalty(d) for d in range(-510,511)}


def odds_rows():
    raw=2*np.arange(512,dtype=np.int64)[None,:]+1
    h=np.arange(-255,256,dtype=np.int64)[:,None]
    num=raw*(256+h);den=num+(1024-raw)*(256-h)
    return np.clip((num*32768+den//2)//den,1,32767)>>6


def load(source,folder,prices):
    info=json.loads((source/'identity.json').read_text())
    hist=np.zeros((len(info),6,COUNT,COUNT,512,2),dtype=np.int64)
    for s,m in enumerate(info):
        p=folder/(m['case']+'.csv.gz')
        if sha(p)!=m['bins_sha']:raise ValueError('population signature')
        for row in csv.DictReader(gzip.open(p,'rt')):
            f,a,b,i,z,o=map(int,row.values())
            if a+b>=COUNT:raise ValueError('unsupported span')
            hist[s,f,a,b,i]=z,o
        if hist[s].sum()!=m['native_bins'] or (hist[s]*prices).sum()!=m['anchor_frac']:raise ValueError('wrong native J')
    return hist,[m['case'] for m in info],[m['picture_bits'] for m in info]


def charge(hist,prices,indices):
    shape=hist.shape[:-2]+(len(GRID),)
    costs=np.zeros(shape,dtype=np.int64)
    present=np.argwhere(hist.sum(axis=(-1,-2))>0)
    a,b=prices[indices,0],prices[indices,1]
    # Sparse states avoid a dense matrix product in cells absent from the windows.
    for keys in present:
        key=tuple(keys);h=hist[key];v=np.flatnonzero(h.sum(axis=1))
        costs[key]=a[:,v]@h[v,0]+b[:,v]@h[v,1]
    return costs


def select(c,bits,parent,objective):
    if not np.any(c):return parent
    den=math.prod(bits);weights=[den//v for v in bits];ws=sum(weights);n=len(bits)
    diff=c-c[:,parent+255:parent+256];best=None;offset=parent
    for j,h in enumerate(GRID):
        penalty_cost=PENALTY[h-parent]
        d=[int(diff[s,j]) for s in range(n)]
        mean=sum(z*w for z,w in zip(d,weights))
        if objective=='pooled':
            key=(n*mean+ws*penalty_cost,abs(h-parent),h)
        else:
            key=(max((z+penalty_cost)*w for z,w in zip(d,weights)),mean+ws*penalty_cost,abs(h-parent),h)
        if best is None or key<best:best=key;offset=h
    return offset


def fit(costs,bits,objective):
    model={stage:np.zeros((6,COUNT,COUNT),dtype=np.int16) for stage in ('family','position','extent','joint')}
    for f in range(6):
        c=costs[:,f];root=select(c.sum(axis=(1,2)),bits,0,objective);model['family'][f]=root
        for a in range(COUNT):model['extent'][f,a]=select(c[:,a].sum(axis=1),bits,root,objective)
        for pos in range(COUNT):
            terms=[(a,pos-a) for a in range(pos+1)]
            pooled=sum(c[:,a,b] for a,b in terms);shared=select(pooled,bits,root,objective)
            for a,b in terms:
                model['position'][f,a,b]=shared
                model['joint'][f,a,b]=select(c[:,a,b],bits,shared,objective)
    return model


def evaluate(costs,models,bits,names,source,held=''):
    out=[];base=costs[:,:,:,:,255].sum(axis=(2,3))
    for objective,stages in models.items():
        for name,offset in stages.items():
            ix=offset.astype(np.int64)+255
            shifted=np.take_along_axis(costs,np.broadcast_to(ix[None,...,None],costs.shape[:-1]+(1,)),axis=-1)[...,0].sum(axis=(2,3))
            for seq,(den,case) in enumerate(zip(bits,names)):
                for kind in ('group','sig','greater','all'):
                    ids=[i for i in range(6) if kind=='all' or ('group','sig','greater')[i%3]==kind]
                    a=int(base[seq,ids].sum());b=int(shifted[seq,ids].sum())
                    out.append(dict(source=source,omitted=held,case=case,objective=objective,stage=name,kind=kind,
                                    anchor=a,test=b,picture_bits=den,delta_pct=100*(b-a)/32768/den))
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data',required=True,type=Path);p.add_argument('--folder',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path);p.add_argument('--frozen',type=Path)
    args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True);prices=native_table()
    hist,names,b=load(args.data,args.folder,prices);costs=charge(hist,prices,odds_rows())
    if args.frozen:
        params={o:{k:np.array(v,dtype=np.int16) for k,v in d.items()} for o,d in json.loads(args.frozen.read_text()).items()}
        rows=evaluate(costs,params,b,names,'heldout');source=args.frozen
    else:
        if set(names)!=set(TRAIN) or len(names)!=4:raise ValueError('frozen development set')
        params={o:fit(costs,b,o) for o in ('pooled','safe')}
        source=args.out/'frozen.json';publish(source,json.dumps({o:{k:v.tolist() for k,v in d.items()} for o,d in params.items()},separators=(',',':'))+'\n')
        rows=evaluate(costs,params,b,names,'development')
        for i,name in enumerate(names):
            other=[j for j in range(4) if j!=i];l=[b[j] for j in other]
            models={o:fit(costs[other],l,o) for o in ('pooled','safe')}
            rows.extend(evaluate(costs[i:i+1],models,[b[i]],[name],'leave-one-sequence-out',name))
    write_csv(args.out/'evaluation.csv',rows)
    publish(args.out/'fit_identity.json',json.dumps(dict(sources=sha(args.data/'identity.json'),model=sha(source),cases=names,
                       grid=len(GRID),compiler_table=sha(ROOT/'source/Lib/CommonLib/Contexts.cpp')),indent=2)+'\n')


if __name__=='__main__':main()
