#!/usr/bin/env python3
"""Use causal curvature, with per-picture reset, to audit whether the R103 slope is transferable."""
import argparse
from collections import Counter
import csv
from functools import lru_cache
from itertools import accumulate
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE,TRAIN
from ts_r85_point import load,verify
from ts_r99_prefix import M
from ts_r103_probe import WORK as SOURCE,FIXED
from ts_r104_overlap import raw,project

WORK=ROOT/'runs/ts_r105'


def split(name):
    """Bracket availability is picture-constant on this single-slice path.
    Recover only a unique assignment of complete skip subsequences, also
    matching the independent R102 interval trace's per-picture Q15 total."""
    data=raw(name)
    rec,source=verify(SOURCE/'traces'/name)
    _,folder=verify(FIXED/'v102'/name)
    if rec['inputs']['target']!=sha(folder.parent/'ok.json'):raise ValueError('unregistered R102 input')
    costs=list(accumulate((PRICE[e[4]][e[5]] for e in data),initial=0))
    events=[]
    for line in (folder/'account.log').read_text().splitlines():
        if not line.startswith('R78_P '):continue
        index,branch,family,n,_,cost,*_=map(int,line.split()[1:])
        if branch==28 and family==5:
            events.append((index,n,cost))
    with (source/'pictures.csv').open() as fp:
        packets=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(fp)]
    @lru_cache(None)
    def ways(i,k):
        if i==len(events):return [()] if k==len(data) else []
        index,n,cost=events[i]
        suffix=[]
        if k+n<=len(data) and costs[k+n]-costs[k]==cost:
            suffix.extend([((index,k,k+n),*later) for later in ways(i+1,k+n)])
        suffix.extend(ways(i+1,k))
        return suffix[:2]
    results=ways(0,0)
    if len(results)!=1:raise ValueError('ambiguous picture assignment')
    active={index:(lo,hi) for index,lo,hi in results[0]}
    if any(p['index']!=i or (i not in active and any(p[k] for k in ('total','renorm','flush','escape'))) for i,p in enumerate(packets)):
        raise ValueError('different arithmetic boundaries')
    return [(packets[i]['poc'],data[lo:hi]) for i,(lo,hi) in active.items()]


def evaluate(name,regularizer,fp):
    out=[]
    for poc,events in split(name):
        print(2,file=fp)
        u=v=0
        c=Counter(events=0,changed=0,delta_q15=0,static_q15=0,positive=0,negative=0,concordant=0,flipped=0)
        max_k=max_num=0
        for _,l,r,n,j,b,g,z,centre,q0,d0 in events:
            s=z-centre
            p=2*j+1
            extra=s*s*p*(1024-p)
            den=regularizer+v+extra
            k=(2*M*u+den)//(2*den)
            if not (den>0 and den*(2*k-1)<=2*M*u<=den*(2*k+1)):raise ValueError('bad certificate')
            q=project(j,s,k)
            d=PRICE[q][b]-PRICE[j][b]
            print(j,b,s,k,q,d,file=fp)
            c.update(events=1,changed=int(q!=j),delta_q15=d,static_q15=d0,positive=int(d>0),negative=int(d<0),
                     concordant=int((q0-j)*(q-j)>0),flipped=int((q0-j)*(q-j)<0))
            max_num=max(max_num,abs(2*M*u+den))
            max_k=max(max_k,abs(k))
            u+=s*(1024*b-p)
            v+=extra
        out.append(dict(name=name,poc=poc,u=u,v=v,max_k=max_k,numerator_bits=max_num.bit_length(),**c))
    total={k:sum(r[k] for r in out) for k in c}
    record=dict(name=name,training=int(name in TRAIN),pictures=len(out),**total,
        max_k=max(x['max_k'] for x in out),numerator_bits=max(x['numerator_bits'] for x in out),
        receipt=sha(SOURCE/'traces'/name/'ok.json'))
    print(name,round(total['static_q15']/32768,2),round(total['delta_q15']/32768,2),record['numerator_bits'],flush=True)
    return record,out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if len(a.names)!=len(set(a.names)):p.error('duplicated inputs')
    model=load(SOURCE/'model.json')
    k=model['k']
    if not k or tuple(model['training'])!=TRAIN:raise ValueError('invalid prior')
    t=(M*M+k*k-1)//(k*k)
    rows=[];pictures=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        check=Path(tmp)/'input'
        with check.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            print(1,k,t,file=fp)
            for name in a.names:
                row,trace=evaluate(name,t,fp)
                pictures.extend(trace);rows.append(row)
        response=subprocess.check_output(['lake','env','lean','--run','CheckSequentialDensity.lean',str(check)],
                                         cwd=ROOT/'lean',text=True).strip()
        n=sum(x['events'] for x in rows)
        delta=sum(x['delta_q15'] for x in rows)
        if response!=f'segments={len(pictures)} events={n} delta_q15={delta}':raise ValueError(response)
        witness=sha(check)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'prices.csv',rows)
    write_csv(a.out/'pictures.csv',pictures)
    publish_text(a.out/'identity.json',json.dumps(dict(source=sha(SOURCE/'model.json'),k=k,t=t,witness=witness,
        checked=response,checker=sha(ROOT/'lean/CheckSequentialDensity.lean'),
        scope='fractional prices on uniquely segmented real R102 skip events. Exact integers, no wire syntax.'),indent=2)+'\n')
    print(response)


if __name__=='__main__':main()
