#!/usr/bin/env python3
"""Discrete minimax price regret over the probability interval spanned by R136 and R139."""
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
from ts_r139_breaks import PRICE,SOURCE,TRAIN,key,projection,fit,read

WORK=ROOT/'runs/ts_r141'


def minimax(a,b):
    if not 0<=b<=a<512:raise ValueError('endpoints')
    def costs(j):
        x=2*j+1
        values=[(1024-x)*p+x*q for p,q in PRICE]
        best=min(values[a],values[b])
        return [c-best for c in values]
    lo=costs(b);hi=costs(a)
    values=list(map(max,lo,hi))
    value=min(values)
    r=a if values[a]==value else values.index(value)
    return r,value,values[a],values[b]


def tables(weights):
    both=[];proof=[]
    for i in (1,3):
        row=[]
        for j in range(512):
            z=projection(*weights[i],j)
            r,c,a,b=minimax(j,z)
            if c>min(a,b):raise ValueError('bad risk')
            row.append((z,r,c,a,b))
            proof.append(dict(votes=i//2+1,j=j,alternative=z,choice=r,risk=c,base=a,other=b))
        both.append(row)
    return both,proof


def measure(name,events,tab,f):
    total=Counter(events=len(events));details=defaultdict(Counter)
    for poc,l,t,k,j,y,_ in events:
        g,m,_=key(l,t,k)
        z=r=j
        if m>0:
            z,r,c,a,b=tab[m-1][j]
            info=dict(selected=1,hits=y,lower=2*z+1,upper=2*j+1,choice=2*r+1,risk=c,risk_base=a,
                      risk_other=b,restored=PRICE[z][y]-PRICE[j][y],robust=PRICE[r][y]-PRICE[j][y],
                      middle=PRICE[(j+z+1)//2][y]-PRICE[j][y],wins=int(PRICE[r][y]<PRICE[j][y]),
                      losses=int(PRICE[r][y]>PRICE[j][y]))
            total.update(info);details[k,m].update(info)
        print(3,l,t,k,j,y,z,r,file=f)
    parts=[]
    for (k,m),v in sorted(details.items()):
        distance=max(0,v['lower']-1024*v['hits'],1024*v['hits']-v['upper'])
        parts.append(dict(name=name,k=k,m=m,outside_distance=distance/1024,**v))
    return dict(name=name,fit=int(name in TRAIN),**total),parts


def audit(out):
    original=SOURCE/'r139_breaks/first'
    source=load(original/'identity.json')
    control=load(SOURCE/'r137_surplus/first/identity.json')
    if source['source']!=sha(SOURCE/'r137_surplus/first/identity.json'):raise ValueError('changed inputs')
    with (original/'points.csv').open() as f:old={r['name']:r for r in csv.DictReader(f)}
    data={name:read(name) for name in old}
    if (any(s[1]!=control['receipts'][name] for name,s in data.items()) or
        list(fit(data)[1])!=source['model']):raise ValueError('different fit')
    tab,proof=tables(source['weights'])
    rows=[];parts=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'states'
        with path.open('x') as f:
            for a,b in PRICE:print(0,a,b,file=f)
            print(1,*source['model'],file=f)
            for r in proof:print(2,*(r[k] for k in ('votes','j','alternative','choice','risk')),file=f)
            for name,(events,_) in data.items():
                point,extra=measure(name,events,tab,f)
                if point['restored']!=int(old[name]['restored']):raise ValueError('prior')
                rows.append(point);parts+=extra
        checked=subprocess.check_output(['lake','env','lean','--run','CheckBorderRegret.lean',str(path)],
                                        cwd=ROOT/'lean',text=True).strip()
        totals=[sum(r[k] for r in rows) for k in ('events','selected','restored','robust','risk')]
        if checked!='events={} active={} old={} fee={} risk={}'.format(*totals):raise ValueError('different minima')
        witness=sha(path)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',rows);write_csv(out/'groups.csv',parts);write_csv(out/'table.csv',proof)
    meta=dict(source=sha(original/'identity.json'),proof=witness,checked=checked,
              lean=sha(ROOT/'lean/TSPred/BorderRegret.lean'),checker=sha(ROOT/'lean/CheckBorderRegret.lean'),
              scope='Risk in 1024 times Q15, calibrated endpoint interval required. Conditional expectation only. Observations in Q15.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(checked)
    for r in rows:print(r['name'],*(round(r[k]/32768,3) for k in ('restored','middle','robust')))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    audit(p.parse_args().out.resolve())
