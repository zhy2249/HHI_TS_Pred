#!/usr/bin/env python3
"""Validate native temporal-input differences and reference-safe source decisions at matched original TUs."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r54_actual import load

B=32768


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--vectors',type=Path,default=ROOT/'runs/ts_r54/vectors');p.add_argument('--sources',type=Path,default=ROOT/'runs/ts_r58/sources')
    p.add_argument('--proof',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    points=[];details=[];ids=[]
    for n in a.names:
        x,fl,W,fr,m=load(a.vectors,n);trace=a.work/n/'events_1.txt';verify=next(v for v in json.loads((a.proof/'identity.json').read_text()) if v['name']==n)
        if verify['trace']!=sha(trace):raise ValueError('unverified reference-target replay')
        other={}
        for ln in trace.read_text().splitlines():
            if ln.startswith('R58_D '):
                *k,o,f,cross,energy,noise=map(int,ln.split()[1:]);key=tuple(k)
                if f-o!=cross or key in other:raise ValueError('nonmatching source correction')
                other[key]=o,f,energy,noise
        part=x[(x[:,1]==0)&(x[:,8]==1)]
        if len(part)!=len(other):raise ValueError('missing true luma pairs')
        local=[]
        for z in part:
            i,c=map(int,z[:2]);k=tuple(z[:6]);o,f,energy,noise=other[k];num,den=fr[i,c]
            if o!=z[19]:raise ValueError('different original integer decision')
            r=int(z[16]);a0=r*den+o*num<0;af=r*den+f*num<0
            for label,cond in [('display',a0),('filtered',af),('reference_safe',a0 and f<=0),('pareto',a0 and r<=0 and o<=0),('display_safe',a0 and o<=0)]:
                use=bool(z[9] and cond)
                local.append((i,label,use,r/B if use else 0.,o*num/den/B if use else 0.,
                    f*num/den/B if use else 0.,int(energy) if use else 0,bool(noise),bool(z[9]),bool(z[9] and a0!=af)))
        for first in (0,1):
            for label in ('display','filtered','reference_safe','pareto','display_safe'):
                p1=[v for v in local if v[0]>=first and v[1]==label];bits=sum(m['bits'][first:])
                sr=sum(z[3] for z in p1);ds=sum(z[4] for z in p1)
                points.append(dict(name=n,first_poc=first,policy=label,available=sum(z[8] for z in p1),switched=sum(z[2] for z in p1),
                         observed_source_difference=sum(z[7] and z[8] for z in p1),display_vs_filtered_choice_diff=sum(z[9] for z in p1),
                         R_bits=sr,display_D_bits=ds,filtered_D_bits=sum(z[5] for z in p1),disturbance_energy=sum(z[6] for z in p1),anchor_bits=bits,
                         prefilter_display_J_pct=100*(ds+sr)/bits))
        ids.append(dict(name=n,source=sha(a.sources/n/'identity.json'),trace=sha(trace),judged=len(other)))
    write_csv(out/'points.csv',points);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
