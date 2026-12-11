#!/usr/bin/env python3
"""Fit two decoder-known TS odds corrections on the fixed class-D sources and price frozen rules on C/E."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import subprocess

import numpy as np

from ts_grid_fit import native_table
from ts_r20_results import publish,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import D,INDEX,FEE


DEVELOPMENT=('BasketballPass_s96_q27','BQSquare_s96_q27')
LEAVES=((0,0),(1,0),(1,1),(2,0),(2,1))


def load_cases(report,work):
    rows={}
    for d in report:
        ids=json.loads((d/'identity.json').read_text())
        detail={r['name']:r for r in csv.DictReader((d/'points.csv').open())}
        for item in ids['cases']:
            name=item['name'];f=work/name/'hist.csv'
            if name in rows or sha(f)!=item['hist']:raise ValueError('source histogram changed or repeated')
            h=Counter()
            for r in csv.DictReader(f.open()):
                if int(r['known']):h[tuple(int(r[k]) for k in ('raw_high','rank_high','row','bin'))]+=int(r['count'])
            rows[name]=(h,item,detail[name])
    return rows


def leaf_costs(h,price,kind,side):
    hist=np.zeros((512,2),dtype=np.int64)
    for (raw,rank,row,b),n in h.items():
        if kind==0 or (raw if kind==1 else rank)==side:hist[row,b]+=n
    return np.sum(price[INDEX]*hist[None,:,:],axis=(1,2),dtype=np.int64)+FEE


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reports',type=Path,nargs='+',required=True);p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    rows=load_cases(a.reports,a.work);train=Counter()
    for name in DEVELOPMENT:train.update(rows[name][0])
    price=native_table();winners={};scores={}
    for k,s in LEAVES:
        values=leaf_costs(train,price,k,s);idx=int(np.argmin(values));winners[k,s]=idx;scores[k,s]=int(values[idx])
    cert=a.work/'class_d_fit.txt'
    witness=[(0,j,int(v[0]),int(v[1])) for j,v in enumerate(price)]
    witness.extend((1,*k,n) for k,n in sorted(train.items()))
    witness.extend((2,k,s,int(D[winners[k,s]]),scores[k,s]) for k,s in LEAVES)
    publish(cert,''.join(' '.join(map(str,row))+'\n' for row in witness))
    lean=subprocess.check_output(['lake','env','lean','--run','CheckTemporalRankFit.lean',str(cert.resolve())],cwd=ROOT/'lean',text=True).strip()
    def price_of(k,side,row,b):
        return int(price[INDEX[winners[k,side],row],b])
    points=[]
    for name,(h,identity,detail) in rows.items():
        native=pooled=raw_cost=rank_cost=cross=spread=0
        for (a0,r0,j,b),n in h.items():
            native+=n*int(price[j,b]);pooled+=n*price_of(0,0,j,b)
            raw_cost+=n*price_of(1,a0,j,b);rank_cost+=n*price_of(2,r0,j,b)
            cross+=n*price_of(2,a0,j,b)
            if a0!=r0:spread+=n*abs(price_of(2,0,j,b)-price_of(2,1,j,b))
        if abs(rank_cost-cross)>spread or native!=int(detail['eligible_cost']):raise ValueError('native total or proved feature bound disagrees')
        bits=int(detail['native_picture_bits'])
        points.append(dict(name=name,role='development' if name in DEVELOPMENT else 'C/E evaluation',native_bits=bits,
            known=sum(h.values()),different=int(detail['raw_rank_disagree']),native_frac=native,
            pooled_delta_frac=pooled-native,raw_delta_frac=raw_cost-native,rank_delta_frac=rank_cost-native,
            rank_extra_over_pooled_bits=(rank_cost-pooled)/32768,rank_change_pct=100*(rank_cost-native)/32768/bits,
            rank_minus_raw_same_table_frac=rank_cost-cross,same_table_spread_bound_frac=spread))
    write_csv(a.out/'points.csv',points)
    result=dict(training=list(DEVELOPMENT),parameter_domain='0, -1, +1, ... -64, +64; fixed decoder table; native row preserved on unknown',
        objectives=[dict(kind=k,side=s,shift=int(D[winners[k,s]]),penalized_frac=scores[k,s]) for k,s in LEAVES],
        proof=lean,certificate=sha(cert),sources={str(r):sha(r/'identity.json') for r in a.reports},
        conclusion_scope='fixed-history integer fractional price, per-picture true rank checked; transport and full BD separate')
    publish(a.out/'identity.json',json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
