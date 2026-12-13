#!/usr/bin/env python3
"""Do certainty of at least three and certainty of exactly two separate the first-pass high class?"""
import argparse
from collections import Counter,defaultdict
import gzip
import json
import math
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import TRAIN,PRICE
from ts_r85_point import load,verify
from ts_r87_pool import fit,project
from ts_r99_prefix import records

WORK=ROOT/'runs/ts_r111'
MODEL=ROOT/'docs/experiments/results/r109_contrast/first/identity.json'


def inputs(name):
    model=load(MODEL)
    (a,b),(c,d)=model['high'],model['low']
    base=ROOT/f'runs/ts_r109/fit_{a}_{b}_low_{c}_{d}'/name
    m,folder=verify(base)
    if (m['inputs']['exe']!=model['observer'] or m['inputs']['r100']!=sha(ROOT/'runs/ts_r102/fixed/v100'/name/'ok.json')):
        raise ValueError('wrong source')
    paid,_=verify(ROOT/'runs/ts_r109/fixed/v109'/name)
    paid100,_=verify(ROOT/'runs/ts_r109/fixed/v100'/name)
    if paid['delta_q15']-paid100['delta_q15']!=m['stats']['delta_q15']:raise ValueError('different arithmetic branch')
    return gzip.decompress((folder/'bins.gz').read_bytes()).decode(),sha(base/'ok.json')


def generate(data):
    current={}
    for i,k,l,t,a,b,x,r,s,gt,par,post,j,q,lw,bits,d in records(data):
        if not i:current={}
        if not x:
            current[k]=(0,0);g=0
        else:
            L=current[l] if l>=0 else (min(3,a),)*2
            T=current[t] if t>=0 else (min(3,b),)*2
            lo=max(L[0],T[0]);hi=max(L[1],T[1])
            if not (lo<=min(3,max(a,b))<=hi):raise ValueError('prediction')
            if s!=(0 if hi<2 else 2 if lo>=2 else 1):raise ValueError('coarse prediction')
            g=0 if s!=2 else 1 if lo==3 else 2 if hi==3 else 3
            if gt:current[k]=(2+par-int(hi>=2+par),3)
            else:current[k]=(max(1,lo),max(1,hi))
        if not current[k][0]<=min(3,x)<=current[k][1]:raise ValueError('level')
        yield i,k,l,t,a,b,x,r,s,gt,par,post,q,lw,g


def histogram(data):
    h=defaultdict(lambda:[0,0])
    for row in generate(data):
        *_,b,par,post,j,lw,g=row
        if g:h[0,g,j][b]+=1
    return h


def process(name,model,fp):
    data,source=inputs(name)
    counters=[Counter(count=0,ones=0,expected=0,actual_two=0,changed=0,delta_q15=0,base=0) for _ in range(3)]
    pos=0
    print(3,int(name in TRAIN),file=fp)
    for row in generate(data):
        pos+=1
        i,k,l,t,a,b,x,r,s,gt,par,post,j,lw,g=row
        q=j
        if g:
            q=project(model['pools'][g-1],j)
            counters[g-1].update(count=1,ones=gt,expected=2*j+1,actual_two=max(a,b)==2,
                changed=q!=j,delta_q15=PRICE[q][gt]-PRICE[j][gt],base=PRICE[j][gt])
        print(4,*row,q,file=fp)
    summary={k:sum(r[k] for r in counters) for k in counters[0]}
    print(name,[round(r['delta_q15']/32768,2) for r in counters],round(summary['delta_q15']/32768,2),flush=True)
    return dict(name=name,training=int(name in TRAIN),positions=pos,**summary,source=source),[
            dict(name=name,class_id=g+1,**r) for g,r in enumerate(counters)]


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    dev=[histogram(inputs(n)[0]) for n in TRAIN]
    model=fit(dev,0,3)
    rows=[];cells=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        f=Path(tmp)/'proof'
        with f.open('x') as fp:
            den=math.lcm(*(u+v for u,v in model['pools']))
            print(0,den,file=fp)
            for (x,y),(u,v) in zip(model['masses'],model['pools'],strict=True):
                print(1,x,y,den*u//(u+v),u,v,file=fp)
            for x,y in PRICE:print(2,x,y,file=fp)
            for name in dict.fromkeys([*TRAIN,*a.names]):
                r,g=process(name,model,fp)
                rows.append(r);cells.extend(g)
        status=subprocess.check_output(['lake','env','lean','--run','CheckFirstPassInterval.lean',str(f)],
                                        cwd=ROOT/'lean',text=True).strip()
        n,u,d=[sum(z[k] for z in rows) for k in ('positions','count','delta_q15')]
        if status!=f'positions={n} active={u} delta_q15={d}':raise ValueError(status)
        witness=sha(f)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'points.csv',rows)
    write_csv(a.out/'states.csv',cells)
    publish_text(a.out/'identity.json',json.dumps(dict(training=TRAIN,model=model,individual=[fit([h],0,3) for h in dev],
         checked=status,witness=witness,checker=sha(ROOT/'lean/CheckFirstPassInterval.lean'),
         scope='same GT1 high population as R109, replayed on actual bins, fractional price only'),indent=2)+'\n')
    print(status)
