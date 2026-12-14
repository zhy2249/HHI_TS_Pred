#!/usr/bin/env python3
"""Causal picture-local mixtures of R136, R139 and the R141 minimax action. No sequence state or future labels."""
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
from ts_r85_point import load
from ts_r113_bet import advance,blend,MANTISSA
from ts_r139_breaks import PRICE,SOURCE,key,read
from ts_r141_regret import tables

WORK=ROOT/'runs/ts_r142'
ARMS=('base_pool','base_split','hedge_pool','hedge_split')


def measure(name,events,tab,fp):
    # Only active events affect states. New picture is identified even if
    # all its early bins bypass the gate.
    last=None;ordered=set();total=Counter();groups=defaultdict(Counter)
    for poc,l,t,k,j,y,_ in events:
        if poc!=last:
            if poc in ordered:raise ValueError('bad order')
            print(4,file=fp)
            ordered.add(poc);last=poc;bank=Counter()
        _,m,_=key(l,t,k)
        if m<1:continue
        z,r,_,_,_=tab[m-1][j]
        price=lambda row:PRICE[row][y]
        fields=[]
        for i,arm in enumerate(ARMS):
            a=j if i<2 else r
            g=k if i%2 else 0
            s=bank[arm,g]
            q=blend(a,z,s)
            fields.extend((s,q))
            d=price(q)-price(j)
            total[arm]+=d
            groups[arm,poc,g].update(events=1,other=price(a)-price(j),full=price(z)-price(j),mix=d)
            bank[arm,g]=advance(s,price(a)-price(z))
        print(5,l,t,k,j,y,*fields,file=fp)
        total.update(active=1,restored=price(z)-price(j),robust=price(r)-price(j))
    detail=[]
    for (arm,poc,g),v in groups.items():
        oracle=min(v['other'],v['full'])
        excess=v['mix']-oracle
        if v['mix']-v['full']!=excess-max(0,v['full']-v['other']):raise ValueError('decomposition')
        total[arm+'_segments']+=1;total[arm+'_oracle']+=oracle;total[arm+'_excess']+=excess
        detail.append(dict(name=name,arm=arm,poc=poc,group=g,**v,oracle=oracle,excess=excess))
    return dict(name=name,pictures=len(ordered),**total),detail


def audit(out):
    before=SOURCE/'r141_regret/first'
    model=load(SOURCE/'r139_breaks/first/identity.json')
    control=load(SOURCE/'r137_surplus/first/identity.json')
    if load(before/'identity.json')['source']!=sha(SOURCE/'r139_breaks/first/identity.json'):
        raise ValueError('wrong risk model')
    with (before/'points.csv').open() as f:expected={r['name']:r for r in csv.DictReader(f)}
    tab,proof=tables(model['weights'])
    rows=[];detail=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'states'
        with path.open('x') as f:
            for a,b in PRICE:print(0,a,b,file=f)
            print(1,*MANTISSA,file=f)
            print(2,*model['model'],file=f)
            for r in proof:print(3,*(r[k] for k in ('votes','j','alternative','choice')),file=f)
            for name,sig in control['receipts'].items():
                events,digest=read(name)
                row,extra=measure(name,events,tab,f)
                if digest!=sig or any(row[k]!=int(expected[name][k]) for k in ('restored','robust')):
                    raise ValueError('different experts')
                rows.append(row);detail+=extra
        checked=subprocess.check_output(['lake','env','lean','--run','CheckBorderMix.lean',str(path)],
                                         cwd=ROOT/'lean',text=True).strip()
        n=sum(r['pictures'] for r in rows);active=sum(r['active'] for r in rows)
        if checked!=f'pictures={n} active={active} fees='+' '.join(str(sum(r[k] for r in rows)) for k in ARMS):
            raise ValueError('different state machine')
        proof=sha(path)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',rows);write_csv(out/'segments.csv',detail)
    meta=dict(prior=sha(before/'identity.json'),source=sha(ROOT/'source/Lib/CommonLib/TsTemporalEvidence.h'),
              checker=sha(ROOT/'lean/CheckBorderMix.lean'),lean=sha(ROOT/'lean/TSPred/BorderMix.lean'),checked=checked,
              proof=proof,scope='Q15 only. Per-picture trial states. Pictures with no explicit skip events are not counted.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(checked)
    for r in rows:print(r['name'],*(round(r[k]/32768,2) for k in ARMS))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    audit(p.parse_args().out.resolve())
