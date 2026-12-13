#!/usr/bin/env python3
"""Causal log-area innovation. Fit exact within-picture pairs only on the established C calibration points."""
import argparse
from collections import Counter,defaultdict
import gzip
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE
from ts_r85_point import verify,load
from ts_r87_pool import project
from ts_r99_prefix import M,records
from ts_r113_bet import MANTISSA,advance,blend
from ts_r115_remainder import TRAIN
from ts_r121_shape import WORK as INPUT,index,level,adjust
from ts_target_scope import GROUPS

WORK=ROOT/'runs/ts_r122/shift'


def raw(name):
    if GROUPS[name.split('_')[1]] not in ('C','B'):raise ValueError('RA local scope')
    ref,origin=verify(INPUT/'raw'/name)
    arm,folder=verify(INPUT/'level_mix'/name)
    if arm['inputs']['source']!=ref['inputs']['source']:raise ValueError('wrong support pair')
    data=gzip.decompress((folder/'events.gz').read_bytes()).decode()
    return data,sha(folder.parent/'ok.json')


def group(e):
    poc,serial,c,depth,w,h,lim,en,sbt,bd,ip,si,prior,prev,ci,tid,merge,f,k,j,y,b,d=e
    if not si:return index(f,k) if k else -1
    if depth or not en or sbt or bd or max(w,h)>1<<lim:return -1
    return 10+c+(prior if c==2 else 0)


def events(data):
    for e in records(data):
        i=group(e)
        if i<0:continue
        j=e[-2];p=2*j+1
        yield e,i,64*level(e[4],e[5]),p*(1024-p),1024*e[-3]-p


def moments(data):
    buckets=defaultdict(Counter)
    for e,g,x,v,r in events(data):
        buckets[e[0],g].update(n=1,w=v,h=x*v,xx=x*x*v,r=r,t=x*r)
    return buckets


def fit(archive):
    u=[0]*14;v=[0]*14
    for name in TRAIN:
        for (poc,g),s in moments(archive[name][0]).items():
            u[g]+=s['w']*s['t']-s['h']*s['r']
            v[g]+=s['w']*s['xx']-s['h']**2
    slopes=[]
    for a,b in zip(u,v,strict=True):
        if b<0 or (not b and a):raise ValueError('bad normal matrix')
        k=0 if a<=0 else (2*M*a+b)//(2*b)
        if k>2**24:raise ValueError('range')
        slopes.append(k)
    return u,v,slopes


def predict(j,k,z):
    d=k*z
    return project([(1<<22)+max(d,0),(1<<22)+max(-d,0)],j)


def evaluate(name,data,slopes,fp=None):
    cent=defaultdict(lambda:[0,0]);scores=Counter()
    groups=defaultdict(Counter)
    if fp:print(3,int(name in TRAIN),file=fp)
    for e,g,x,v,error in events(data):
        poc,serial,c,depth,w,h,lim,en,sbt,bd,ip,si,prior,prev,ci,tid,merge,f,k,j,y,b,d=e
        key=poc,g
        total,height=cent[key]
        if total>=1<<49:total=height=0
        total+=v;height+=v*x
        cent[key]=[total,height]
        z=x-(height+total//2)//total
        q=predict(b,slopes[g],z)
        m=blend(b,q,scores[key])
        charge=PRICE[q][y]-PRICE[b][y]
        extra=PRICE[m][y]-PRICE[b][y]
        scores[key]=advance(scores[key],-charge)
        if d!=PRICE[b][y]-PRICE[j][y]:raise ValueError('unverified base')
        if fp:print(4,c,depth,w,h,lim,en,sbt,bd,ip,si,prior,poc,g,b,y,total,height,z+640,q,m,file=fp)
        groups[g].update(events=1,hits=y,changed=q!=b,mixed=m!=b,level=d,delta=charge,adaptive=extra,
                         fixed=d+charge,combined=d+extra,better=extra<0,worse=extra>0)
    return [dict(name=name,stage=g,slope=slopes[g],**s) for g,s in sorted(groups.items())]


def audit(names,out):
    archive={n:raw(n) for n in dict.fromkeys([*TRAIN,*names])}
    u,v,k=fit(archive)
    print(k,flush=True)
    details=[];cases=[]
    WORK.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as space:
        path=Path(space)/'proof'
        with path.open('x') as fp:
            for i in MANTISSA:print(0,i,file=fp)
            for a,b in PRICE:print(1,a,b,file=fp)
            for a,b,s in zip(u,v,k,strict=True):print(2,a,b,s,file=fp)
            for n,(data,receipt) in archive.items():
                rows=evaluate(n,data,k,fp)
                totals=Counter()
                for r in rows:totals.update({x:t for x,t in r.items() if x not in ('name','stage','slope')})
                if totals['level']!=load(INPUT/'level_mix'/n/'ok.json')['amount']:raise ValueError('level cost')
                cases.append(dict(name=n,training=int(n in TRAIN),**totals,receipt=receipt))
                details+=rows
                print(n,*[round(totals[z]/32768,2) for z in ('level','delta','adaptive','fixed','combined')],flush=True)
        check=subprocess.check_output(['lake','env','lean','--run','CheckExposureShift.lean',str(path)],
                                cwd=ROOT/'lean',text=True).strip()
        n,base,adaptive=[sum(row[key] for row in cases) for key in ('events','delta','adaptive')]
        if check!=f'events={n} raw={base} mix={adaptive}':raise ValueError(check)
        proof=sha(path)
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'groups.csv',details);write_csv(out/'points.csv',cases)
    meta=dict(training=TRAIN,checked=check,proof=proof,checker=sha(ROOT/'lean/CheckExposureShift.lean'),
              u=u,v=v,slopes=k,scope='fixed R114 Q15, including R120 level mix, no arithmetic or timing claim')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(check)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.out.resolve())
