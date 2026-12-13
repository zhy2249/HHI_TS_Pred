#!/usr/bin/env python3
"""TS selection under a one-sided envelope. Purchase rate with the existing 512-row Q15 tariff."""
import argparse
from collections import Counter,defaultdict
from fractions import Fraction
import gzip
import json
from pathlib import Path
import re
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE
from ts_r85_point import verify,load
from ts_r99_prefix import records
from ts_r115_remainder import TRAIN
from ts_r118_selection import sample,WORK as AREA
from ts_r119_build import WORK


def mode(e):
    return 0 if e[14] else 1 if e[13] else 2


def row(model,arm,f,k,j):
    if arm=='raw' or f or k not in (1,2):return j
    return model[k][arm][j]


def observe(name,work,arm='raw',model=None):
    point,txt,_=sample(name,work,arm,model,cell=mode,project_row=row)
    if arm=='raw' and (AREA/arm/name/'ok.json').exists():
        _,prev=verify(AREA/arm/name)
        if txt!=gzip.decompress((prev/'events.gz').read_bytes()).decode():raise ValueError('changed native trajectory')
    _,base=verify(work/arm/name)
    tids={int(x):int(y) for x,y in re.findall(r'^POC\s+(\d+)\s+LId:\s*0\s+TId:\s*(\d+)\s*\(',
                    (base/'reader.log').read_text(),re.M)}
    if len(tids)!=point['frames']:raise ValueError('missing TId')
    return point,list(records(txt)),tids


def update(pair,j,y):
    pair[1-y]+=1023-2*j if y else 2*j+1


def best(m,j):
    if m[0]>=m[1]:return j
    a=(2*j+1)*m[0]
    b=(1023-2*j)*m[1]
    return min(range(j,-1,-1),key=lambda k:a*PRICE[k][1]+b*PRICE[k][0])


def derive(data,fp):
    strata={k:[[512,512] for _ in range(4)] for k in (1,2)}
    pool={k:[512,512] for k in strata}
    for dev,name in enumerate(TRAIN):
        _,events,tids=data[name]
        for e in events:
            poc,c=e[:2];j,y=e[16:18];k=mode(e);tid=tids[poc]
            print(1,dev,tid,c,e[13],e[14],j,y,file=fp)
            if c or not k:continue
            update(strata[k][2*dev+min(1,tid)],j,y)
            update(pool[k],j,y)
    out={}
    for k in strata:
        bound=max(strata[k],key=lambda p:Fraction(*p))
        print(2,k-1,*pool[k],*bound,file=fp)
        out[k]=dict(strata=strata[k],combined=pool[k],upper=bound,
              pooled=[best(pool[k],j) for j in range(512)],robust=[best(bound,j) for j in range(512)])
        for j,(q,r) in enumerate(zip(out[k]['pooled'],out[k]['robust'],strict=True)):
            print(3,k-1,j,q,r,file=fp)
    return out


def audit(names,work,out):
    for key,digest in load(work/'mirror/build.json').items():
        if sha(Path(key))!=digest:raise ValueError('build resources')
    keys=list(dict.fromkeys([*TRAIN,*names]))
    raw={n:observe(n,work) for n in keys}
    points=[];cells=[]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        witness=Path(tmp)/'cert'
        with witness.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            model=derive(raw,fp)
            for name in keys:
                true,origin,tids=raw[name]
                points.append(true)
                alternatives=[]
                for arm in ('pooled','robust'):
                    pt,events,layers=observe(name,work,arm,model)
                    if layers!=tids:raise ValueError('TId changed')
                    points.append(pt);alternatives.append(events)
                chunks=defaultdict(Counter)
                for e,l,h in zip(origin,*alternatives,strict=True):
                    poc,c,joint,w,z,lw,lh,bits,enabled,cbf,sbt,bdpcm,f,ip,si,disabled,j,y,_,_=e
                    k=mode(e);q=l[-2];r=h[-2]
                    if e[:-2]!=l[:-2] or e[:-2]!=h[:-2] or q!=row(model,'pooled',f,k,j) or r!=row(model,'robust',f,k,j):
                        raise ValueError('not paired')
                    print(4,c,joint,w,z,lw,lh,bits,enabled,cbf,sbt,bdpcm,ip,si,j,y,q,r,file=fp)
                    a=chunks[f,k,min(1,tids[poc])]
                    a.update(events=1,ones=y,nominal=2*j+1,adjusted=2*r+1,
                             yes_mass=(1023-2*j)*y,no_mass=(2*j+1)*(1-y),updates=int(r!=j),
                             baseline=PRICE[j][y],pooled_q15=l[-1],robust_q15=h[-1])
                for (f,k,t),a in sorted(chunks.items()):
                    u,v=model[k]['upper'] if not f and k else (1,1)
                    active=(u<v)
                    cells.append(dict(name=name,family=f,mode=k,upper_layers=t,applied=int(active),
                          outside=int(active and (512+a['yes_mass'])*v>(512+a['no_mass'])*u),**a))
        status=subprocess.check_output(['lake','env','lean','--run','CheckModeSelection.lean',str(witness)],
                                       cwd=ROOT/'lean',text=True).strip()
        sums=[sum(x['delta_q15'] for x in points if x['arm']==arm) for arm in ('pooled','robust')]
        count=sum(x['events'] for x in points if x['arm']=='raw')
        if status!=f'events={count} pooled={sums[0]} robust={sums[1]}':raise ValueError(status)
        proof=sha(witness)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',points);write_csv(out/'cells.csv',cells)
    publish_text(out/'identity.json',json.dumps(dict(training=TRAIN,models=model,checked=status,witness=proof,
       checker=sha(ROOT/'lean/CheckModeSelection.lean'),binary=sha(work/'mirror/DecoderApp'),
       scope='Fixed R114 trajectory. Q15 optimum under upper odds, original SPS. Diagnostic arithmetic only.'))+'\n')
    print(status)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    audit(args.names,args.work.resolve(),args.out.resolve())
