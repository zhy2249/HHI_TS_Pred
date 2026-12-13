#!/usr/bin/env python3
"""Conditional parity after rank>1. Price the finite static row problem separately from native CABAC."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE
from ts_r85_point import verify
from ts_r111_interval import inputs,generate
from ts_r115_remainder import TRAIN
from ts_target_scope import role

WORK=ROOT/'runs/ts_r124'


def cost(h,j):
    return h[0]*PRICE[j][0]+h[1]*PRICE[j][1]


def optimum(h):
    return min(range(511,-1,-1),key=lambda j:cost(h,j))


def write_events(stream,fp,training):
    print(1,int(training),file=fp)
    stats=[Counter() for _ in range(5)];levels=defaultdict(Counter)
    for e in stream:
        i,k,left,top,a,b,x,r,s,gt,par,post,j,lw,g=e
        print(2,*e,file=fp)
        if x:levels[min(5,max(a,b))][min(5,x)]+=1
        if gt:
            stats[g][par]+=1
            stats[4][par]+=1
    return stats,levels


def audit(names,out):
    cases=list(dict.fromkeys([*TRAIN,*names]))
    records={};receipts={};base={}
    for name in cases:
        t,seq,_,length,_=name.split('_')
        if t!='RA' or length!='n33' or role('RA',seq)!='primary':
            raise ValueError('C 33 signed rank traces only')
        data,receipts[name]=inputs(name)
        records[name]=list(generate(data))
        m,_=verify(ROOT/'runs/ts_r122/fixed/v122'/name)
        base[name]=m['base_bits']
    points=[];details=[];laws=[]
    WORK.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as area:
        witness=Path(area)/'events'
        with witness.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            model=[Counter() for _ in range(5)]
            for name in TRAIN:
                counts,_=write_events(records[name],fp,True)
                for a,b in zip(model,counts,strict=True):a.update(b)
            fixed=list(map(optimum,model))
            print(3,file=fp)
            for name in cases:
                counts,lvl=write_events(records[name],fp,False)
                local=list(map(optimum,counts))
                lo=sum(cost(h,j) for h,j in zip(counts[:4],local[:4]))-cost(counts[4],local[4])
                frozen=sum(cost(h,j) for h,j in zip(counts[:4],fixed[:4]))-cost(counts[4],fixed[4])
                print(4,lo,frozen,file=fp)
                points.append(dict(name=name,fit=int(name in TRAIN),positions=len(records[name]),
                    bins=sum(counts[4].values()),anchor_bits=base[name],oracle_vs_oracle_q15=lo,
                    frozen_vs_frozen_q15=frozen,local_normalized_pct=100*lo/32768/base[name],receipt=receipts[name]))
                for g,h in enumerate(counts):
                    details.append(dict(name=name,group=g,even=h[0],odd=h[1],local=local[g],learned=fixed[g],
                                        local_q15=cost(h,local[g]),frozen_q15=cost(h,fixed[g])))
                for p,levels in sorted(lvl.items()):
                    laws.append(dict(name=name,predictor_cap5=p,**{f'x{k}':levels[k] for k in range(1,6)}))
                print(name,sum(counts[4].values()),round(lo/32768,2),round(frozen/32768,2))
        status=subprocess.check_output(['lake','env','lean','--run','CheckParityOrder.lean',str(witness)],
                                         cwd=ROOT/'lean',text=True).strip()
        ps,n,a,b=[sum(x[k] for x in points) for k in ('positions','bins','oracle_vs_oracle_q15','frozen_vs_frozen_q15')]
        if status!=f'positions={ps} bins={n} local={a} frozen={b}':raise ValueError(status)
        digest=sha(witness)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',points);write_csv(out/'buckets.csv',details);write_csv(out/'histogram.csv',laws)
    meta=dict(training=TRAIN,rows=fixed,checked=status,proof=digest,checker=sha(ROOT/'lean/CheckParityOrder.lean'),
              scope='Real R108 first-pass events. Optimal static parity rows vs one optimal static row. No native adaptive or byte claim.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(status)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.out.resolve())
