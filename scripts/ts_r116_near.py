#!/usr/bin/env python3
"""Condition the R114 skip price on causal near-end silent neighbours, with a common correction as control."""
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
from ts_r85_point import verify
from ts_r87_pool import fit,project
from ts_r115_remainder import R112,EDGE,read,PRICE,TRAIN,GROUPS

WORK=ROOT/'runs/ts_r116'


def trace(name):
    samples,sources=read(name)
    _,folder=verify(R112/'trace'/name)
    raw=gzip.decompress((folder/'HHI_R86_EDGE.gz').read_bytes())
    out=[]
    for sample,r in zip(samples,EDGE.iter_unpack(raw),strict=True):
        _,_,_,_,_,_,k,_,value,l,t,_,_=r
        if value!=sample[-1]:raise ValueError('nonidentical bit')
        n=sum(m%2 for m in (l,t) if m>=0)
        label=3-(n-k) if n>=k else 0
        out.append((l,t,k,sample[-2],value,label))
    return out,sources


def hist(data):
    tab=defaultdict(lambda:[0,0])
    for _,_,_,j,b,g in data:tab[0,g,j][b]+=1
    return tab


def train(seq):
    m=fit([hist(events) for events in seq],0,3)
    m['common']=[sum(t[i] for t in m['masses']) for i in (0,1)]
    return m


def evaluate(name,events,model,fp,centered=False):
    by=defaultdict(Counter)
    print(3,int(name in TRAIN),file=fp)
    for l,t,k,j,b,g in events:
        m=model['pools'][g-1] if g else [1,1]
        if centered:
            m=[m[0]*model['common'][1],m[1]*model['common'][0]]
        q=project(m,j) if g else j
        common=project(model['common'],j) if g else j
        d=PRICE[q][b]-PRICE[j][b]
        f=PRICE[common][b]-PRICE[j][b]
        by[g].update(events=1,ones=b,original=2*j+1,corrected=2*q+1,
                     base_q15=PRICE[j][b],common_q15=f,ordered_q15=d,extra_q15=d-f,
                     changed=int(q!=j),wins=int(d<0),losses=int(d>0))
        print(4,l,t,k,j,b,g,q,common,file=fp)
    seq=name.split('_')[1]
    use=('fit' if name in TRAIN else 'other_qp' if seq in {t.split('_')[1] for t in TRAIN}
         else 'other_sequence') if GROUPS[seq]=='C' else 'supplementary'
    row=Counter()
    for v in by.values():row.update(v)
    print(name,use,round(row['common_q15']/32768,3),round(row['ordered_q15']/32768,3),flush=True)
    return dict(name=name,usage=use,**row),[dict(name=name,cell=g,difference=3-g if g else 'fallback',**v)
                                            for g,v in sorted(by.items())]


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--centered',action='store_true',help='R117: divide out the common fitted odds')
    a=p.parse_args()
    data={n:trace(n) for n in dict.fromkeys([*TRAIN,*a.names])}
    model=train([data[n][0] for n in TRAIN])
    rows=[];cells=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as td:
        f=Path(td)/'ledger'
        with f.open('x') as fp:
            if a.centered:print(5,file=fp)
            den=math.lcm(*(u+v for u,v in model['pools']))
            print(0,den,file=fp)
            for (x,y),(u,v) in zip(model['masses'],model['pools'],strict=True):print(1,x,y,den*u//(u+v),u,v,file=fp)
            for x,y in PRICE:print(2,x,y,file=fp)
            for name,(events,source) in data.items():
                row,group=evaluate(name,events,model,fp,a.centered)
                rows.append(row);cells.extend(group)
        result=subprocess.check_output(['lake','env','lean','--run','CheckNearResidual.lean',str(f)],
                                      cwd=ROOT/'lean',text=True).strip()
        n,x,y=[sum(r[k] for r in rows) for k in ('events','common_q15','ordered_q15')]
        if result!=f'events={n} common={x} ordered={y}':raise ValueError(result)
        proof=sha(f)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'points.csv',rows);write_csv(a.out/'cells.csv',cells)
    publish_text(a.out/'identity.json',json.dumps(dict(training=TRAIN,centered=a.centered,model=model,individual=[train([data[n][0]]) for n in TRAIN],
        sources={n:d[1] for n,d in data.items()},checked=result,witness=proof,checker=sha(ROOT/'lean/CheckNearResidual.lean'),
        scope='conditional event prices over unchanged R114 decisions; no packet-size inference'),indent=2)+'\n')
    print(result)
