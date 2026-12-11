#!/usr/bin/env python3
"""Apply the already frozen integer price tables to independently signed native histograms."""
import argparse,json
from pathlib import Path
import numpy as np
from ts_grid_fit import native_table,load_panel,evaluate
from ts_r20_results import write_csv,publish
from ts_r20_window import sha


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frozen',required=True,type=Path);p.add_argument('--folder',required=True,type=Path)
    p.add_argument('--data',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    args=p.parse_args()
    desc=json.loads((args.data/'identity.json').read_text())
    names=[f"{r['sequence']}_s{r['start']}_q{r['qp']}" for r in desc]
    frozen={k:np.array(v,dtype=np.int64) for k,v in json.loads(args.frozen.read_text()).items()}
    prices=native_table();h,b=load_panel(args.folder,args.data/'points.csv',args.data/'identity.json',names,prices)
    rows=evaluate(h,b,prices,frozen,names,'heldout','')
    args.out.mkdir(parents=True,exist_ok=True);write_csv(args.out/'points.csv',rows)
    publish(args.out/'identity.json',json.dumps(dict(frozen=sha(args.frozen),source=sha(args.data/'identity.json'),cases=names),indent=2)+'\n')


if __name__=='__main__':main()
