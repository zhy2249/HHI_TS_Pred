#!/usr/bin/env python3
"""Attribute discrepancies in the fixed-decision probability model, without optimizing on the transfer windows."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import sha
from ts_r85_point import load
from ts_r135_joint import SOURCE,KEYS,TRAIN,M,read,model,index,predict,PRICE


def estimate(name,arm,observations,table):
    info=Counter()
    for (l,t,k,j,y),n in observations.items():
        d=table[index(l,t,k)]
        p=2*j+1;v=p*(1024-p);r=1024*y-p
        up=(2**22+max(d,0))*p
        down=(2**22+max(-d,0))*(1024-p)
        q=predict(j,d,1)
        if q!=512*up//(up+down):raise ValueError('tilt')
        original=p if y else 1024-p
        selected=2*q+1 if y else 1023-2*q
        exact=up if y else down
        info.update(events=n,linear=-n*r*d,curvature=n*v*d*d,
                    rational=n*math.log2(original*(up+down)/(1024*exact)),
                    projection=n*math.log2(original/selected),
                    q15=n*(PRICE[q][y]-PRICE[j][y]))
    approx=(info['curvature']+2*M*info['linear'])/(2*M*M*math.log(2))
    odds=info['rational'];proj=info['projection'];actual=info['q15']/32768
    return dict(name=name,arm=arm,fit=int(name in TRAIN),events=info['events'],q15=info['q15'],
                linear_numerator=info['linear'],curvature_numerator=info['curvature'],quadratic=approx,
                rational=odds,grid=proj,actual=actual,nonlinear=odds-approx,grid_shift=proj-odds,native=actual-proj)


def audit(out):
    src=SOURCE/'r135_joint/c9'
    anchor=load(src/'identity.json')
    with (src/'points.csv').open() as f:before={r['name']:r for r in csv.DictReader(f)}
    data={n:read(n) for n in before}
    _,m=model(data)
    if any(v!=anchor[k] for k,v in json.loads(json.dumps(m)).items()) or any(data[n][1]!=anchor['receipts'][n] for n in data):
        raise ValueError('different model or traces')
    rows=[]
    for name,raw in data.items():
        hist=Counter(x[1:] for x in raw[0])
        for arm in KEYS[1:]:
            row=estimate(name,arm,hist,m['tables'][arm])
            if row['q15']!=int(before[name][arm]):raise ValueError('different deployed prices')
            rows.append(row)
    totals=[]
    for group in ('training','other33','mall65'):
        for arm in KEYS[1:]:
            part=[r for r in rows if r['arm']==arm and group==(
                'training' if r['fit'] else 'other33' if '_n33_' in r['name'] else 'mall65')]
            values={key:sum(r[key] for r in part) for key in rows[0] if key not in ('name','arm','fit')}
            totals.append(dict(group=group,arm=arm,**values))
            if arm in ('sum','joint'):print(group,arm,*(round(values[x],3) for x in ('quadratic','rational','grid','actual')))
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'points.csv',rows);write_csv(out/'groups.csv',totals)
    publish_text(out/'identity.json',json.dumps(dict(source=sha(src/'identity.json'),prices=sha(src/'points.csv'),
       scope='Float logarithms for attribution. Q15 and quadratic numerators exact. Overlapping 65 frames kept separate.'),indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    audit(p.parse_args().out.resolve())
