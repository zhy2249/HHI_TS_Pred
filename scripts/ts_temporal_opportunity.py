#!/usr/bin/env python3
"""Finite constant-odds opportunity on each measured window, for diagnosis of frozen-table transfer."""
import argparse
import json
from pathlib import Path
import numpy as np
from ts_grid_fit import native_table
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r61_reference import load as amplitude
from ts_r62_zero import load as zero
from ts_support_fit import charge,odds_rows


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--kind',choices=['coefficient','zero'],required=True)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--frozen',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    key,reader=('temporal',amplitude) if a.kind=='coefficient' else ('support',zero)
    frozen=np.asarray(json.loads((a.frozen/'frozen.json').read_text())['model'][key]);fam,K=frozen.shape
    details=[];points=[];prices=native_table();grid=odds_rows()
    for name in a.names:
        h,m=reader(a.work,name);cost=charge(h.sum(axis=0)[:,:K],prices,grid);bv=sum(m['bits']);totals=[0]*4
        for f in range(fam):
            for k in range(K):
                c=cost[f,k];trained=int(frozen[f,k]);base=int(c[255]);j=min(range(511),key=lambda i:(int(c[i]),abs(i-255),i))
                changed=int(c[trained+255])-base;best=int(c[j])-base
                # Two actual causal experts versus the family of all constant shifts. Perfect hindsight is charged nowhere here.
                allowed=(0,trained,-trained)
                three=min(int(c[s+255])-base for s in allowed)
                if a.kind=='coefficient' and f in (2,5):continue
                for ix,val in enumerate((changed,min(0,changed),three,best)):totals[ix]+=val
                details.append(dict(name=name,family=f,band=k,bins=int(h[:,f,k].sum()),frozen=trained,best=j-255,
                    frozen_bits=changed/32768,two_expert_bits=min(0,changed)/32768,symmetric_experts_bits=three/32768,any_constant_bits=best/32768))
        points.append(dict(name=name,anchor_bits=bv,**{k:100*v/32768/bv for k,v in zip(('frozen','two_experts','with_reflection','any_constant'),totals)}))
    write_csv(out/'details.csv',details);write_csv(out/'points.csv',points)
    publish(out/'identity.json',json.dumps(dict(scope='per-window hindsight; no transmission or access to future outcomes in a decoder',frozen=sha(a.frozen/'frozen.json'),
        inputs={n:sha(a.work/n/'identity.json') for n in a.names}),indent=2)+'\n')


if __name__=='__main__':main()
