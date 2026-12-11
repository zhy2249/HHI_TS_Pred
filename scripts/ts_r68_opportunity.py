#!/usr/bin/env python3
"""Bound the fixed-odds savings available inside each native skip-area class."""
import argparse,json,math
from pathlib import Path
import numpy as np
from ts_grid_fit import native_table
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r67_area import load
from ts_support_fit import charge,odds_rows

GRID=(0,-32,32,-64,64,-128,128)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);prices=native_table();mapping=odds_rows();rows=[]
    for n in a.names:
        h,m=load(a.work,n);source=h.sum(axis=0)[0,:16]
        for k,tab in [('prior',source.sum(axis=0)),('area_prior',source)]:
            c=charge(tab,prices,mapping);native=c[...,255];v=c[...,np.array(GRID)+255].min(axis=-1);limit=c.min(axis=-1)
            cells=int((tab.sum(axis=(-1,-2))>0).sum());bits=sum(m['bits']);raw=int(native.sum())
            rows.append(dict(name=n,model=k,cells=cells,reference_bits=bits,grid_best_pct=100*(int(v.sum())-raw)/32768/bits,
                 full511_best_pct=100*(int(limit.sum())-raw)/32768/bits,ideal_max_model_fee_pct=100*cells*math.log2(len(GRID))/bits))
    write_csv(out/'points.csv',rows);publish(out/'identity.json',json.dumps(dict(scope='per-window hindsight likelihood opportunity, no deployment credit',grid=GRID,inputs={n:sha(a.work/n/'identity.json') for n in a.names}),indent=2)+'\n')


if __name__=='__main__':main()
