#!/usr/bin/env python3
"""Join true per-TU R/D to the cost gap of the actual native terminal, w/o re-running quantization."""
import argparse
import collections
import csv
import gzip
import json
from pathlib import Path

import numpy as np
from ts_grid_fit import native_table
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r54_actual import load,consider

B=32768


def choose_gaps(w,name,x):
    receipt=w/name/'ok.json';m=json.loads(receipt.read_text());d=receipt.parent/m['attempt'];p=d/'trace.log.gz'
    if sha(p)!=m['hashes']['trace.log.gz']:raise ValueError('wrong native survivor trace')
    gaps={};last=None
    for ln in gzip.open(p,'rt'):
        if ln.startswith('R53_Q '):last=list(map(int,ln.split()[1:]))
        elif ln.startswith('R52_EDIT '):
            v=list(map(int,ln.split()[1:]));key=tuple(v[:6]);target=v[7]
            if last is None or (key[0],key[1],key[4],key[5],v[6])!=(last[0],last[1],last[4],last[5],last[6]):
                raise ValueError('terminal vector did not own sparse change')
            if key in gaps:raise ValueError('duplicate committed terminal')
            gaps[key]=last[8] if target<0 else last[15+target];last=None
    result=[]
    for row in x:
        key=tuple(row[:6])
        if (key in gaps)!=bool(row[8]):raise ValueError('price and sparse path scope differ')
        result.append(gaps.pop(key,0))
    if gaps:raise ValueError('unpaid changes')
    return np.array(result),sha(receipt)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--vectors',type=Path,default=ROOT/'runs/ts_r54/vectors')
    p.add_argument('--shadow',type=Path,default=ROOT/'runs/ts_r53/shadow');p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);points=[];sources=[]
    for n in a.names:
        x,floor,_,fr,meta=load(a.vectors,n);g,receipt=choose_gaps(a.shadow,n,x)
        r,d,t=consider(x,floor,'native',native_table()[:1]);r,d,t=r[:,0],d[:,0],t[:,0]
        for first in (0,1):
            scope=(x[:,0]>=first)&x[:,9].astype(bool);bits=sum(meta['bits'][first:])
            for budget in (32768,2*32768,4*32768,8*32768,None):
                need=scope&(g<=budget if budget is not None else True);choose=need&t
                rb=int(r[choose].sum())/B;eq=0.
                for (poc,c),(num,den) in fr.items():
                    z=choose&(x[:,0]==poc)&(x[:,1]==c);eq+=int(d[z].sum())*num/den/B
                points.append(dict(name=n,first_poc=first,limit_bits=budget/B if budget is not None else 'all',
                  available=int(scope.sum()),scored=int(need.sum()),switched=int(choose.sum()),anchor_bits=bits,
                  R_bits=rb,D_equiv=eq,J_pct=100*(rb+eq)/bits))
        sources.append(dict(name=n,survivor_receipt=receipt,actual_price=meta['actual_rates'],actual_inverse=meta['actual_inverse']))
    write_csv(out/'points.csv',points);publish(out/'identity.json',json.dumps(sources,indent=2)+'\n')


if __name__=='__main__':main()
