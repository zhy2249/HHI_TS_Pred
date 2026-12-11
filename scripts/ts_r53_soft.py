#!/usr/bin/env python3
"""Optimize one entropy price per visible TU class against all already-computed terminal survivors."""
import argparse
import csv
import gzip
import json
import math
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from ts_grid_fit import TRAIN,native_table
from ts_r20_results import publish,write_csv
from ts_r20_window import ROOT,sha

BIT=32768
CAP=12*BIT
GATES=('all','bypass')
# ctrl and candidate rows stay separate; in full-rate accounting off always costs exactly zero.
FIELDS=('poc','c','mode','intra','width','height','anchor','negative','silent','signs','all','bypass','orig','last','dc')


def extract(root,name,out):
    rec=root/name/'ok.json';m=json.loads(rec.read_text());loc=rec.parent/m['attempt'];trace=loc/'trace.log.gz'
    if sha(trace)!=m['hashes']['trace.log.gz']:raise ValueError('wrong encoder trace')
    rows=[];samples=[]
    for line in gzip.open(trace,'rt'):
        if not line.startswith('R53_Q '):continue
        vals=list(map(int,line.split()[1:]));z=vals[:15];rel=vals[15:];mode=z[2];count=4 if mode==1 else 8
        if len(rel)!=count or rel[z[6]]!=0 or min(rel)<0 or max(rel)>CAP or z[10]&z[11]!=z[11]:raise ValueError('invalid native terminal vector')
        rows.append(z+rel+[CAP]*(8-count))
    ds=np.asarray(rows,dtype=np.int64)
    if not len(rows):raise ValueError('compile the R53 path-vector diagnostic')
    pts=list(csv.DictReader((loc/'pictures.csv').open()))
    if len(ds)!=sum(int(p['valid']) for p in pts):raise ValueError('incomplete committed paths')
    d=out/name;d.mkdir(parents=True,exist_ok=True);f=d/'terminal.npz'
    # Preserve the Q15 regret vectors exactly. Compression discards no eligible optimum.
    if not f.exists():np.savez_compressed(f,rows=ds.astype(np.int32))
    elif not np.array_equal(np.load(f)['rows'],ds):raise ValueError('existing vector data differs')
    ref=ROOT/'runs/ts_r52/census'/name/'identity.json';cm=json.loads(ref.read_text())
    publish(d/'identity.json',json.dumps(dict(name=name,receipt=sha(rec),rows=sha(f),bits=cm['bits'],anchor=m['anchor']),indent=2)+'\n')


def load(w,n):
    d=w/n;m=json.loads((d/'identity.json').read_text())
    if m['rows']!=sha(d/'terminal.npz'):raise ValueError('terminal population changed')
    return np.load(d/'terminal.npz')['rows'].astype(np.int64),np.asarray(m['bits'])


def class_id(row):
    c,mode,w,h=row[1],row[2],row[4],row[5]
    return (int(c!=0),int(mode),int(w*h).bit_length()-1)


def accounting(x,gate,prices):
    # Return one finite minimum per native price row; max grid prices are independently read from codec constants.
    ids=np.arange(8)[None,:];st=x[:,6];neg=x[:,7,None];silent=x[:,8]
    eligible=((x[:,10+(gate=='bypass'),None]>>ids)&1).astype(bool)
    representative=np.where(x[:,2,None]==1,ids&1,(ids>>1)&1)
    err=representative!=neg;gaps=x[:,15:]
    off=np.minimum(silent,np.where(~eligible,gaps,CAP).min(axis=1))
    zero=np.where(eligible&~err,gaps,CAP).min(axis=1)
    one=np.where(eligible&err,gaps,CAP).min(axis=1)
    z=zero[:,None]-BIT+prices[None,:,0];o=one[:,None]-BIT+prices[None,:,1]
    best=np.minimum(off[:,None],np.minimum(z,o))
    anchor_eligible=eligible[np.arange(len(x)),st]
    anchor_err=err[np.arange(len(x)),st].astype(int)
    old=np.where(anchor_eligible,x[:,12]-BIT,0)
    # Applying native anchor sign correction exactly is supported for unchanged paths.
    anchor_charge=np.where(anchor_eligible[:,None],prices.T[anchor_err]-BIT,0)
    unchanged=best==anchor_charge
    proxy=best-old[:,None]
    return best,proxy,unchanged


def cost_matrix(rows,prices):
    result={}
    for ix in range(0,len(rows),256):
        x=rows[ix:ix+256];labels=[class_id(r) for r in x]
        for label in set(labels):
            sub=x[[v==label for v in labels]]
            group=result.setdefault(label,{gate:np.zeros((2,len(prices)),dtype=np.int64) for gate in GATES})
            for gate in GATES:
                d,px,_=accounting(sub,gate,prices);group[gate][0]+=d.sum(axis=0);group[gate][1]+=px.sum(axis=0)
    return result


def fit(costs,bits,names):
    model={};labels=set().union(*(costs[n] for n in names))
    total_bits=sum(bits[n] for n in names);common=math.lcm(total_bits,*(bits[n] for n in names))
    weight={n:common//bits[n] for n in names}
    fee=10*BIT*len(names)*(common//total_bits)
    for label in labels:
        best=(0,0,-1);choice=['off',-1]
        for idx,gate in enumerate(GATES):
            present=[n for n in names if label in costs[n]]
            count=costs[present[0]][label][gate].shape[1]
            for j in range(count):
                value=sum(int(costs[n][label][gate][1,j])*weight[n] for n in present)+fee
                key=(value,idx,j)
                if key<best:best=key;choice=[gate,j]
        model[' '.join(map(str,label))]=choice
    return model


def evaluate(w,names,model,role,prices):
    out=[]
    for name in names:
        rows,b=load(w,name)
        for first in (0,1):
            portion=rows[rows[:,0]>=first];den=int(b[first:].sum());totals=np.zeros(7,dtype=np.int64)
            for start in range(0,len(portion),512):
                x=portion[start:start+512];labels=[class_id(v) for v in x]
                for label in set(labels):
                    sub=x[[v==label for v in labels]];gate,j=model.get(' '.join(map(str,label)),['off',-1]);totals[0]+=len(sub)
                    if gate=='off':continue
                    v,p,u=accounting(sub,gate,prices[j:j+1]);v=v[:,0];p=p[:,0];same=u[:,0]
                    totals[1]+=len(sub);totals[2]+=np.count_nonzero(~same);totals[3]+=v.sum();totals[4]+=p.sum()
                    totals[5]+=p[same].sum();totals[6]+=p[~same].sum()
            out.append(dict(name=name,role=role,first_poc=first,native_tus=int(totals[0]),enabled_tus=int(totals[1]),
                path_changed=int(totals[2]),trellis_delta=int(totals[3]),corrected_proxy=int(totals[4]),unchanged_exact_frac=int(totals[5]),
                changed_proxy_frac=int(totals[6]),anchor_bits=den,trellis_pct=100*totals[3]/BIT/den,proxy_pct=100*totals[4]/BIT/den))
    return out


def certificate(x,prices,path):
    # Re-use actual observed vectors, exercising every row with synthetic-free inputs.
    order=sorted(range(len(x)),key=lambda i:((int(i)*2654435761)&0xffffffff,i))[:32]
    subset=x[order];lines=[]
    for gate in GATES:
        vals,proxy,unchanged=accounting(subset,gate,prices)
        for i,u in enumerate(subset):
            m=int(u[2]);n=4 if m==1 else 8
            for j in range(len(prices)):
                z,o=prices[j]
                vals0=[m,int(u[7]),int(u[6]),int(z),int(o),int(u[8]),int(u[10+(gate=='bypass')]),int(u[12]),
                    int(vals[i,j]),int(proxy[i,j]),int(unchanged[i,j]),*map(int,u[15:15+n])]
                lines.append(' '.join(map(str,vals0)))
    path.write_text('\n'.join(lines)+'\n')
    return subprocess.check_output(['lake','env','lean','--run','CheckSoftSyndrome.lean',str(path.resolve())],cwd=ROOT/'lean',text=True).strip()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['extract','train','test','check','individual'])
    p.add_argument('names',nargs='*');p.add_argument('--work',required=True,type=Path);p.add_argument('--out',type=Path)
    p.add_argument('--source',type=Path,default=ROOT/'runs/ts_r53/shadow');p.add_argument('--frozen',type=Path);a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    if a.action=='extract':
        for n in a.names:extract(a.source.resolve(),n,w)
        return
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);p0=native_table()
    if a.action=='check':
        ids=[]
        for n in a.names:
            r,_=load(w,n);gz=w/n/'lean_soft_vectors.txt.gz'
            with tempfile.TemporaryDirectory(dir=w/n) as tmp:
                f=Path(tmp)/'vectors.txt';verified=certificate(r,p0,f);packed=gzip.compress(f.read_bytes(),mtime=0)
            if gz.exists() and gz.read_bytes()!=packed:raise ValueError('soft certificate changed')
            gz.write_bytes(packed);ids.append(dict(name=n,sha=sha(gz),checked=verified))
        publish(out/'signatures.json',json.dumps(ids,indent=2)+'\n');return
    if a.action=='individual':
        curves=[];bounds=[]
        for n in a.names:
            r,b=load(w,n);data=cost_matrix(r,p0);den=int(b.sum());raw=adj=0
            for label,x in data.items():
                best_raw=min(0,min(int(x[g][0].min()) for g in GATES))
                best_adj=min(0,min(int(x[g][1].min()) for g in GATES))
                raw+=best_raw;adj+=best_adj
                for gate in GATES:
                    for metric,idx in [('trellis',0),('anchor_corrected',1)]:
                        j=int(x[gate][idx].argmin());v=int(x[gate][idx,j])
                        curves.append(dict(name=n,channel=label[0],dq=label[1],log2_area=label[2],gate=gate,
                            score=metric,row=j,frac_delta=v,anchor_bits=den))
            bounds.append(dict(name=n,committed_tus=len(r),unpenalized_trellis_pct=100*raw/BIT/den,
                             unpenalized_corrected_proxy_pct=100*adj/BIT/den))
        write_csv(out/'bounds.csv',bounds);write_csv(out/'cells.csv',curves);return
    if a.action=='train':
        names=TRAIN;cs={};bits={}
        for n in names:
            r,b=load(w,n);cs[n]=cost_matrix(r,p0);bits[n]=int(b.sum())
        model=fit(cs,bits,names);path=out/'frozen.json';publish(path,json.dumps(model,sort_keys=True,separators=(',',':'))+'\n')
        rows=evaluate(w,names,model,'development',p0)
        for n in names:rows.extend(evaluate(w,[n],fit(cs,bits,[v for v in names if v!=n]),'leave_one_out',p0))
    else:
        names=a.names;path=a.frozen;rows=evaluate(w,names,json.loads(path.read_text()),'heldout',p0)
    write_csv(out/'points.csv',rows);publish(out/'identity.json',json.dumps(dict(frozen=sha(path),inputs={n:sha(w/n/'identity.json') for n in names}),indent=2)+'\n')


if __name__=='__main__':main()
