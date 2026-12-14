#!/usr/bin/env python3
"""Separate the two independent endpoint likelihoods and test a shared slope per silent endpoint."""
import argparse
from collections import Counter,defaultdict
import csv
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import group,PRICE
from ts_r85_point import load
from ts_r99_prefix import M
from ts_r115_remainder import TRAIN
from ts_r122_shift import predict
from ts_r129_silence import row_set,stage
from ts_r130_centre import SOURCE

WORK=ROOT/'runs/ts_r131'
ARMS=('both_quiet','one_quiet','both_active','per_quiet','unseen')
ABLAT=('separate','any_quiet')


def weights(g):
    if not 0<=g<7:raise ValueError(g)
    m=(2,1,1,0,2,1,0)[g]
    return (int(m==2),int(m==1),int(m==0),m,int(g in (0,2)) if g<4 else m)


def fit(data):
    cells=defaultdict(Counter)
    for name in TRAIN:
        for e,_,k,_,_,j in data[name][0]:
            g=group(e)
            if g==7:continue
            p=2*j+1;x=64*k;v=p*(1024-p);r=1024*e.bit-p
            cells[name,e.poc,g].update(w=v,h=v*x,xx=v*x*x,r=r,t=x*r)
    stats=[]
    for idx in range(5):
        u=v=0
        for (_,_,g),a in cells.items():
            m=weights(g)[idx]
            u+=m*(a['w']*a['t']-a['h']*a['r'])
            v+=m*m*(a['w']*a['xx']-a['h']**2)
        if v<=0:raise ValueError('singular')
        k=max(0,(2*M*u+v)//(2*v))
        if k>2**23:raise ValueError('slope range')
        stats.append((u,v,k))
    return stats


def step(bank,g,k,j,slopes):
    if g==7:return 0,0,[j]*5
    w,h=bank.get(g,(0,0))
    if w>=2**49:w=h=0
    p=2*j+1;x=64*k;v=p*(1024-p)
    w+=v;h+=v*x
    bank[g]=w,h
    z=x-(h+w//2)//w
    rows=[predict(j,m*s,z) if m else j for m,s in zip(weights(g),slopes,strict=True)]
    return w,h,rows


def collect(name,data,slopes,fp):
    current=None;bank={};seen=set();whole=Counter()
    groups=defaultdict(Counter)
    for e,_,k,_,_,j in data:
        if e.poc!=current:
            if e.poc in seen:raise ValueError('nonconsecutive POC')
            current=e.poc;seen.add(current);bank={}
            print(2,int(name in TRAIN),file=fp)
        g=group(e)
        w,h,rows=step(bank,g,k,j,slopes)
        proposed=rows[2-weights(g)[3]] if g<7 else j
        some=proposed if g<7 and weights(g)[3] else j
        print(3,e.dl,e.dr,e.left,e.right,e.w*e.h,g,j,e.bit,w,h,rows[1],proposed,*rows[3:],file=fp)
        changes=dict(n=1,active=int(g<7),ones=e.bit,initial=2*j+1)
        for arm,r in zip(ARMS+ABLAT,rows+[proposed,some],strict=True):
            changes[arm]=PRICE[r][e.bit]-PRICE[j][e.bit]
            changes[arm+'_moves']=int(r!=j)
        if changes['separate']!=sum(changes[key] for key in ARMS[:3]):raise ValueError('component sum')
        whole.update(changes);groups[stage(e.poc),g].update(changes)
    return dict(name=name,fit=int(name in TRAIN),**whole),[dict(name=name,role=p,label=g,**s) for (p,g),s in sorted(groups.items())]


def audit(names,out):
    data={n:row_set(n) for n in dict.fromkeys([*TRAIN,*names])}
    model=load(SOURCE/'identity.json')
    if any(model['receipts'][n]!=z[1] for n,z in data.items()):raise ValueError('not the R129 panel')
    prior=ROOT/'docs/experiments/results/r130_centre/phase'
    with (prior/'points.csv').open() as f:earlier={r['name']:r for r in csv.DictReader(f)}
    params=fit(data);slopes=[v[2] for v in params]
    if list(params[0])!=load(prior/'identity.json')['params'][0]:raise ValueError('changed R130 fit')
    points=[];details=[]
    WORK.mkdir(exist_ok=True,parents=True)
    print(slopes,flush=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'states'
        with path.open('x') as fp:
            for a,b in PRICE:print(0,a,b,file=fp)
            for stats in params:print(1,*stats,file=fp)
            for n,(rows,_) in data.items():
                r,d=collect(n,rows,slopes,fp)
                if r['both_quiet']!=int(earlier[n]['centre']):raise ValueError('old centre')
                points.append(r);details+=d
                print(n,*[round(r[k]/32768,2) for k in ARMS+ABLAT],flush=True)
            print(2,0,file=fp)
        result=subprocess.check_output(['lake','env','lean','--run','CheckEndpointScale.lean',str(path)],
                                       text=True,cwd=ROOT/'lean').strip()
        n=sum(t['n'] for t in points);m=sum(t['active'] for t in points)
        fees=[sum(t[arm] for t in points) for arm in ARMS]
        if result!=f'n={n} active={m} charges='+' '.join(map(str,fees)):raise ValueError(result)
        proof=sha(path)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',points);write_csv(out/'roles.csv',details)
    meta=dict(source=sha(SOURCE/'identity.json'),training=TRAIN,parameters=params,checked=result,proof=proof,
              checker=sha(ROOT/'lean/CheckEndpointScale.lean'),scope='Per-position skip Q15 using actual R126 final rows. No physical stream claim.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.out.resolve())
