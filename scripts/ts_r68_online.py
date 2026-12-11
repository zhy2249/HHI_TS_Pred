#!/usr/bin/env python3
"""Prequential adaptive skip odds; charge native, pooled, area-specific, hierarchical and protected predictors."""
import argparse
import csv
import json
import os
import re
import subprocess
from pathlib import Path
from ts_grid_fit import native_table
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r67_area import load
from ts_wire_replay import build_probe,run_case


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--basis',type=Path,default=ROOT/'runs/ts_r67/counts');p.add_argument('--prior',type=Path,default=ROOT/'docs/experiments/results/r65_evidence/wire')
    p.add_argument('--frozen',type=Path,default=ROOT/'docs/experiments/results/r62_zero/development');p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    model=json.loads((a.frozen/'frozen.json').read_text());pf=a.frozen/'table.txt'
    if sha(pf)!=model['table']:raise ValueError('incorrect fixed gating expert')
    os.environ['HHI_R62_TABLE']=str(pf.resolve())
    if not (w/'DecoderApp').is_file():build_probe(a.build.resolve(),w,ordinary='online_gate')
    mantissa=(ROOT/'source/Lib/CommonLib/TsTemporalEvidence.h').read_text().split('mantissa={',1)[1].split('};',1)[0]
    table=w/'mantissa.txt';publish(table,'\n'.join(re.findall(r'[0-9]+',mantissa))+'\n')
    prices=native_table();allrows=[];pictures=[];points=[];refs=[];old=list(csv.DictReader((a.prior/'pictures.csv').open()))
    for n in a.names:
        rows=run_case(w,out,folder(n),None,policies=(0,4,8,12),profile='online_gate');allrows+=rows
        hist,meta=load(a.basis,n);trace=w/n/'trace.log';samples=[];data=[];cbf=0;base_from_same=0
        if rows[0]['stream_sha']!=meta['stream']:raise ValueError('different online evaluation input')
        for line in trace.read_text().splitlines():
            if line.startswith('R68_V '):samples.append(line[6:])
            if line.startswith('R68_P '):
                i,k,g,num,bits,aa,rr,cc,ff,nn,jj,u,v=map(int,line.split()[1:])
                data.append(dict(name=n,poc=i,band=k,area=g,events=num,ones=bits,native=aa,reference=rr,coarse=cc,independent=ff,nested=nn,
                                 protected=jj,changed_from_native=u,changed_from_reference=v))
            if line.startswith('R65_P '):
                _,f,_,_,base,_,_,computed,_,_=map(int,line.split()[1:])
                if f>0:cbf+=computed-base
                else:base_from_same+=computed-base
        for k in range(6):
            for g in range(11):
                h=hist[:,0,g,k].sum(axis=0);s=[r for r in data if r['band']==k and r['area']==g]
                if [sum(r[key] for r in s) for key in ('events','ones','native')]!=[int(h.sum()),int(h[:,1].sum()),int((h*prices).sum())]:
                    raise ValueError('independent gate raw costs changed')
        base=sum(r['native'] for r in data);ref=sum(r['reference'] for r in data)-base
        if ref!=base_from_same:raise ValueError('different R65 predictor on the identical incoming path')
        registered=[r for r in old if r['name']==n]
        if registered:
            for group,target in [(0,ref),(1,cbf)]:
                actual=sum(int(r['log_evidence'])-int(r['native']) for r in registered if int(int(r['family'])!=0)==group)
                if actual!=target:raise ValueError('independent R65 run disagrees')
        den=rows[0]['anchor_picture_bits']
        for stage in ('reference','coarse','independent','nested','protected'):
            change=sum(r[stage] for r in data)-base
            points.append(dict(name=n,stage=stage,anchor_bits=den,skip_events=sum(r['events'] for r in data),
                skip_frac=change,cbf_frac=cbf,relative_to_R65_bits=(change-ref)/32768,whole_J_pct=100*(change+cbf)/32768/den))
        pictures.extend(data);wf=w/n/'expert_witnesses.txt';publish(wf,'\n'.join(samples)+'\n')
        proof=subprocess.check_output(['lake','env','lean','--run','CheckOnlineOdds.lean',str(table),str(wf)],cwd=ROOT/'lean',text=True).strip()
        refs.append(dict(name=n,input=meta['stream'],probe=sha(w/'DecoderApp'),basis=sha(a.basis/n/'identity.json'),checked_prior=bool(registered),lean=proof,trace=sha(trace)))
    write_csv(out/'wire.csv',allrows);write_csv(out/'points.csv',points);write_csv(out/'pictures.csv',pictures)
    publish(out/'identity.json',json.dumps(refs,indent=2)+'\n')


if __name__=='__main__':main()
