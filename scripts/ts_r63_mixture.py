#!/usr/bin/env python3
"""Use a frozen gate expert and Current in two causal posteriors and verify their native costs."""
import argparse
import csv
import json
import os
import subprocess
from pathlib import Path
import numpy as np
from ts_grid_fit import TRAIN,native_table
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r62_zero import load
from ts_support_fit import odds_rows
from ts_wire_replay import build_probe,run_case


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--frozen',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--basis',type=Path,default=ROOT/'runs/ts_r62/counts');a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    model=json.loads((a.frozen/'frozen.json').read_text());pf=a.frozen/'table.txt'
    if sha(pf)!=model['table']:raise ValueError('different frozen expert')
    os.environ['HHI_R62_TABLE']=str(pf.resolve())
    if not (w/'DecoderApp').exists():build_probe(a.build.resolve(),w,ordinary='adaptive_zero')
    prices=native_table();idx=odds_rows()[np.asarray(model['model']['support'])+255]
    rows=[];pictures=[];summary=[];ids=[]
    for n in a.names:
        rows+=run_case(w,out,folder(n),None,policies=(0,4,8,12),profile='adaptive_zero')
        detail=[];samples=[];trace=w/n/'trace.log';hist,m=load(a.basis,n)
        if rows[-4]['stream_sha']!=m['stream']:raise ValueError('different gate source')
        for ln in trace.read_text().splitlines():
            if ln.startswith('R63_P '):
                i,f,k,num,b,raw,fixed,shared,local,ch=map(int,ln.split()[1:])
                detail.append(dict(name=n,poc=i,family=f,band=k,bins=num,ones=b,native=raw,fixed=fixed,shared=shared,local=local,changed=ch))
            if ln.startswith('R63_V '):samples.append(ln[6:])
        for f in range(5):
            for k in range(5):
                h=hist[:,f,k].sum(axis=0);s=[r for r in detail if r['family']==f and r['band']==k]
                if [sum(r[j] for r in s) for j in ('bins','ones','native','fixed')]!=[int(h.sum()),int(h[:,1].sum()),int((h*prices).sum()),int((h*prices[idx[f,k]]).sum())]:
                    raise ValueError('different source bit or frozen price in prequential evaluation')
        pictures+=detail
        for first in (0,1,9):
            den=sum(m['bits'][first:])
            for scope in ('all','CBF','skip'):
                s=[r for r in detail if r['poc']>=first and (scope=='all' or (r['family']==0)==(scope=='skip'))]
                base=sum(r['native'] for r in s)
                for mode in ('fixed','shared','local'):
                    diff=sum(r[mode] for r in s)-base
                    summary.append(dict(name=n,role='development' if n in TRAIN else 'heldout',scope=scope,first_poc=first,mode=mode,
                        bins=sum(r['bins'] for r in s),delta_frac=diff,anchor_bits=den,J_pct=100*diff/32768/den))
        wf=w/n/'mixture_witnesses.txt';publish(wf,'\n'.join(samples)+'\n')
        check=subprocess.check_output(['lake','env','lean','--run','CheckTemporalMixture.lean',str(wf)],cwd=ROOT/'lean',text=True).strip()
        ids.append(dict(name=n,stream=m['stream'],input=sha(a.basis/n/'identity.json'),lean=check,probe=sha(w/'DecoderApp'),trace=sha(trace),table=sha(pf)))
    write_csv(out/'wire.csv',rows);write_csv(out/'points.csv',summary);write_csv(out/'pictures.csv',pictures)
    publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
