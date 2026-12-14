#!/usr/bin/env python3
"""Bound one-step CABAC rounding opportunities on actual R131 skip states. No new stream or rate inference."""
import argparse
from collections import Counter,defaultdict
import csv
from decimal import Decimal,localcontext,ROUND_HALF_UP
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
from ts_r85_fit import PRICE
from ts_r99_prefix import records
from ts_r131_observe import WORK
from ts_target_scope import GROUPS,role

UNIT=1024*32768


def potential():
    # Same integer recurrence as ts_r78_account.h. Independently check
    # rounding against high precision logarithms on all 256 odd inputs.
    table=[0]
    with localcontext() as ctx:
        ctx.prec=65
        log2=Decimal(2).ln()
        for r in range(1,513):
            x=32768+table[r//2] if r%2==0 else int((32768*Decimal(r).ln()/log2).to_integral_value(rounding=ROUND_HALF_UP))
            if x!=math.floor(32768*math.log2(r)+.5):raise ValueError('potential table mismatch')
            table.append(x)
    return table


def cap(logs):
    bounds=[];extra=0
    for m in range(256):
        p=2*m+1
        lo=hi=0
        for r in range(64,511):
            w=1+r*m//512
            def fee(v):return p*logs[v]+(1024-p)*logs[r-v]
            gain=max(fee(w),fee(max(1,w-1)),fee(min((r+1)//2,w+1)))-fee(w)
            if r<256:lo=max(lo,gain)
            else:hi=max(hi,gain)
        bounds.append(hi)
        extra=max(extra,lo-hi)
    return bounds,extra


def inspect(name,logs,bounds,extra,fp):
    signed,path=verify(WORK/'fixed/v131'/name)
    n=signed['frames']
    if n not in (33,65) or role('RA',name.split('_')[1]) not in ('primary','supplementary'):
        raise ValueError('local profile')
    with (path/'pictures.csv').open() as f:
        order=[int(t['poc']) for t in csv.DictReader(f)]
    if len(order)!=n or len(set(order))!=n:raise ValueError('picture order')
    observed=defaultdict(Counter);hist=Counter()
    for t in records(gzip.decompress((path/'footprint.gz').read_bytes()).decode()):
        poc=t[0];j,b,q,d=t[-4:]
        if not 0<=q<512 or PRICE[q][b]-PRICE[j][b]!=d:raise ValueError('bad row')
        observed[poc].update(events=1,price=PRICE[q][b],delta=d)
        if j!=q:hist[min(q,511-q)]+=1
    ledgers=set();ends=set()
    small=count=0
    for line in (path/'account.log').read_text().splitlines():
        if line.startswith('R78_P '):
            i,arm,f,events,shifts,price,interval,low,minimum=map(int,line.split()[1:])
            if f!=5 or arm!=28:continue
            r=observed[order[i]]
            if (i in ledgers or r['events']!=events or r['price']!=price or
                not 0<=low<=events or not 64<=minimum<=510 or bool(low)!=(minimum<256)):
                raise ValueError('not the deployed intervals')
            ledgers.add(i)
            small+=low;count+=events
        if line.startswith('R78_END '):
            i,arm,shifts,r,size,start,final=map(int,line.split()[1:])
            if arm==28:
                if start!=logs[510] or final!=logs[r] or i in ends:raise ValueError('potential endpoints')
                ends.add(i)
    if len(ends)!=n or not count or count!=sum(x['events'] for x in observed.values()):
        raise ValueError('incomplete source ledger')
    changed=sum(hist.values())
    primary=sum(bounds[m]*v for m,v in hist.items())
    extra_cost=extra*min(changed,small)
    limit=primary+extra_cost
    for m,v in sorted(hist.items()):print(3,m,v,file=fp)
    print(4,count,changed,small,limit,file=fp)
    return dict(name=name,group=GROUPS[name.split('_')[1]],frames=n,events=count,
                changed=changed,all_small_ranges=small,wide_bound=primary/UNIT,
                extra_bound=extra_cost/UNIT,expected_local_bound=limit/UNIT,
                base_bits=signed['base_bits'],normalized_pct=100*limit/(UNIT*signed['base_bits']),
                units=limit,receipt=sha(path.parent/'ok.json'))


def audit(names,out):
    if len(set(names))!=len(names):raise ValueError('duplicate')
    logs=potential();bounds,extra=cap(logs)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        witness=Path(tmp)/'states'
        with witness.open('x') as fp:
            for x in logs:print(0,x,file=fp)
            for i,x in enumerate(bounds):print(1,i,x,file=fp)
            print(2,extra,file=fp)
            rows=[inspect(n,logs,bounds,extra,fp) for n in names]
        test=subprocess.check_output(['lake','env','lean','--run','CheckRangeStep.lean',str(witness)],
                                     cwd=ROOT/'lean',text=True).strip()
        changed=sum(r['changed'] for r in rows);units=sum(r['units'] for r in rows)
        if test!=f'rows=114432 windows={len(rows)} changed={changed} units={units}':raise ValueError(test)
        proof=sha(witness)
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'windows.csv',rows)
    write_csv(out/'caps.csv',[dict(folded=i,nominal_mass=2*i+1,large_upper=v) for i,v in enumerate(bounds)])
    meta=dict(source=sha(ROOT/'scripts/ts_r78_account.h'),small_extra_units=extra,checked=test,proof=proof,
         checker=sha(ROOT/'lean/CheckRangeStep.lean'),
         scope='Applied to skip bins with R131 row changes only. Fixed histories, current midpoint as the true conditional probability, width change at most one unit. No bound on changed histories, actual bytes or BD-Rate.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(test)
    print([(r['name'],round(r['expected_local_bound'],4)) for r in rows])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.out.resolve())
