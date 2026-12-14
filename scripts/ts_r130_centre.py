#!/usr/bin/env python3
"""Paired log-area slope on silent reference endpoints, with and without R129 pooled odds."""
import argparse
from collections import Counter,defaultdict
import csv
import json
import math
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE
from ts_r85_point import load
from ts_r99_prefix import M
from ts_r115_remainder import TRAIN
from ts_r122_shift import predict
from ts_r129_silence import row_set,adjust,stage

WORK=ROOT/'runs/ts_r130'
SOURCE=ROOT/'docs/experiments/results/r129_silence/phase'
ARMS=('pooled','centre','residual')


def base(m,f,k,j):
    return adjust([m],'pooled',f,k,j)


def estimate(cases,m):
    stats=defaultdict(Counter)
    for name in TRAIN:
        for e,f,k,_,_,j in cases[name][0]:
            if not f:continue
            for z,row in enumerate((j,base(m,f,k,j))):
                p=2*row+1;v=p*(1024-p);x=64*k;t=1024*e.bit-p
                stats[z,name,e.poc,f].update(w=v,h=v*x,xx=v*x*x,r=t,t=t*x)
    out=[]
    for group in (0,1):
        u=sum(x['w']*x['t']-x['h']*x['r'] for (z,*_),x in stats.items() if z==group)
        v=sum(x['w']*x['xx']-x['h']**2 for (z,*_),x in stats.items() if z==group)
        if v<=0:raise ValueError('invalid development variance')
        slope=max(0,(2*M*u+v)//(2*v))
        if slope>2**24:raise ValueError('slope not representable')
        out.append((u,v,slope))
    return out


def update(bank,key,k,j,slope):
    if not slope:return j
    w,h=bank.get(key,(0,0))
    if w>=2**49:w=h=0
    p=2*j+1;v=p*(1024-p);x=64*k
    w+=v;h+=x*v
    bank[key]=w,h
    return predict(j,slope,x-(h+w//2)//w)


def check(name,rows,model,params,fp):
    last=None;bank={};seen=set();parts=defaultdict(Counter);total=Counter()
    for e,f,k,_,_,j in rows:
        if e.poc!=last:
            if e.poc in seen:raise ValueError('interleaved pictures')
            last=e.poc;seen.add(last);bank={}
            print(3,int(name in TRAIN),file=fp)
        pooled=base(model,f,k,j)
        centre=update(bank,(0,f),k,j,params[0][2]) if f else j
        after=update(bank,(1,f),k,pooled,params[1][2]) if f else j
        print(4,e.dl,e.dr,e.left,e.right,e.w*e.h,f,e.raw,j,e.bit,pooled,centre,after,file=fp)
        p=2*j+1;z,o=(PRICE[j][i]-PRICE[e.raw][i] for i in (0,1))
        avg=(1024-p)*z+p*o;noise=p*(1024-p)*(o-z)**2;error=(1024*e.bit-p)*(o-z)
        if avg+error!=1024*(PRICE[j][e.bit]-e.native):raise ValueError('unit conversion')
        r=dict(n=1,hits=int(f>0),mean=avg,noise=noise,error=error,
               live=PRICE[j][e.bit]-e.native,pooled=PRICE[pooled][e.bit]-PRICE[j][e.bit],
               centre=PRICE[centre][e.bit]-PRICE[j][e.bit],residual=PRICE[after][e.bit]-PRICE[j][e.bit])
        total.update(r)
        for scope in ('all','silent' if f else 'other'):
            parts[stage(e.poc),scope].update(r)
    detail=[]
    for (role,scope),s in sorted(parts.items()):
        mean=s['mean']/(1024*32768);sigma=math.sqrt(s['noise'])/(1024*32768)
        detail.append(dict(name=name,role=role,scope=scope,**s,expected_bits=mean,conditional_sd=sigma,
                    innovation_ratio=(s['error']/math.sqrt(s['noise'])) if sigma else None))
    return dict(name=name,fit=int(name in TRAIN),**total),detail


def audit(names,out):
    reference=load(SOURCE/'identity.json')
    model=reference['models'][0]
    data={n:row_set(n) for n in dict.fromkeys([*TRAIN,*names])}
    if any(reference['receipts'][n]!=v[1] for n,v in data.items()):raise ValueError('different R129 events')
    with (SOURCE/'points.csv').open() as f:prior={x['name']:x for x in csv.DictReader(f)}
    params=estimate(data,model)
    points=[];details=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        path=Path(temp)/'cert'
        with path.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            for a,b in model['pools']:print(1,a,b,file=fp)
            for row in params:print(2,*row,file=fp)
            for n,(rows,_) in data.items():
                point,parts=check(n,rows,model,params,fp)
                if point['pooled']!=int(prior[n]['pooled']):raise ValueError('baseline')
                points.append(point);details+=parts
                print(n,*[round(point[k]/32768,3) for k in ARMS],flush=True)
            print(3,0,file=fp)
        status=subprocess.check_output(['lake','env','lean','--run','CheckSilentCentre.lean',str(path)],
                                       cwd=ROOT/'lean',text=True).strip()
        n,h,mean,err,noise=[sum(x[k] for x in points) for k in ('n','hits','mean','error','noise')]
        fees=' '.join(str(sum(x[k] for x in points)) for k in ARMS)
        if status!=f'n={n} hits={h} delta={fees} mean={mean} error={err} variance={noise}':raise ValueError(status)
        witness=sha(path)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',points);write_csv(out/'roles.csv',details)
    meta=dict(training=TRAIN,params=params,checked=status,source=sha(SOURCE/'identity.json'),
              checker=sha(ROOT/'lean/CheckSilentCentre.lean'),witness=witness,
              scope='Q15 only. The sum of model variances does not give a confidence bound without conditional calibration. Do not merge overlapping 33 and 65 windows.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(status)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.out.resolve())
