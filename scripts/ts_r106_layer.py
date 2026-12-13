#!/usr/bin/env python3
"""One slope per picture fitted only on earlier pictures of this GOP and temporal layer."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile
from collections import defaultdict

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load
from ts_r85_verify import paired
from ts_r105_sequential import split,PRICE,M,SOURCE
from ts_r104_overlap import project

WORK=ROOT/'runs/ts_r106'


def audit(name,fp,t):
    ref,path,sig,pics,rd=paired(name,'reference')
    tid={int(poc):int(layer) for poc,layer in re.findall(r'^POC\s+(\d+).*?TId:\s*(\d+)',
            (path/'encode.log').read_text(),re.M)}
    if list(tid)!=list(rd) or sig['frames'] not in (33,65):
        raise ValueError('wrong temporal structure')
    states=defaultdict(lambda:[0,0])
    print(2,file=fp)
    rows=[]
    for poc,ev in split(name):
        key=(poc-1)//32,tid[poc]
        u,v=states[key]
        k=(2*M*u+t+v)//(2*(t+v))
        print(3,poc,tid[poc],u,v,k,file=fp)
        du=dv=delta=changed=static=0
        for adj,l,r,n,j,b,g,z,c,q0,d0 in ev:
            s=z-c;p=2*j+1
            q=project(j,s,k)
            cost=PRICE[q][b]-PRICE[j][b]
            print(j,b,s,q,cost,file=fp)
            du+=s*(1024*b-p)
            dv+=s*s*p*(1024-p)
            delta+=cost
            changed+=q!=j
            static+=d0
        states[key]=[u+du,v+dv]
        rows.append(dict(name=name,poc=poc,layer=tid[poc],group=key[0],k=k,u=u,v=v,du=du,dv=dv,
                events=len(ev),changed=changed,static_q15=static,delta_q15=delta))
    summary={k:sum(r[k] for r in rows) for k in ('changed','events','static_q15','delta_q15')}
    return rows,dict(name=name,**summary,carry=sum(r['v']>0 for r in rows),pictures=len(rows),
            max_k=max(abs(r['k']) for r in rows),source=sha(SOURCE/'traces'/name/'ok.json'),
            anchor=ref['outputs']['encode.log'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if len(a.names)!=len(set(a.names)):p.error('duplicate names')
    model=load(SOURCE/'model.json')
    k=model['k']
    t=(M*M+k*k-1)//(k*k)
    points=[];rows=[]
    WORK.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as stage:
        f=Path(stage)/'data'
        with f.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            print(1,k,t,file=fp)
            for name in a.names:
                r,m=audit(name,fp,t)
                points.append(m);rows.extend(r)
                print(name,round(m['static_q15']/32768,2),round(m['delta_q15']/32768,2),m['carry'],flush=True)
        status=subprocess.check_output(['lake','env','lean','--run','CheckLayerSlope.lean',str(f)],
                                       cwd=ROOT/'lean',text=True).strip()
        n=sum(v['events'] for v in points)
        d=sum(v['delta_q15'] for v in points)
        if status!=f'pictures={len(rows)} events={n} delta_q15={d}':raise ValueError(status)
        witness=sha(f)
    a.out.mkdir(parents=True,exist_ok=True)
    write_csv(a.out/'prices.csv',points)
    write_csv(a.out/'pictures.csv',rows)
    publish_text(a.out/'identity.json',json.dumps(dict(source=sha(SOURCE/'model.json'),k=k,t=t,checked=status,
        checker=sha(ROOT/'lean/CheckLayerSlope.lean'),witness=witness,
        scope='R102 skip tokens, exact integer diagnostic only. No production state or wire syntax.'),indent=2)+'\n')
    print(status)
