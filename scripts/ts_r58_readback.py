#!/usr/bin/env python3
"""Verify the native reference-source correction and the committed acceptance statistics."""
import argparse
import json
import csv
import subprocess
from pathlib import Path
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--case',required=True,type=Path);p.add_argument('--preprocessed',type=Path,default=ROOT/'runs/ts_r58/sources');p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();rec=a.case/'ok.json';m=json.loads(rec.read_text());d=rec.parent/m['attempt'];out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    raw=d/'encode.stderr'
    if sha(raw)!=m['outputs']['encode.stderr']:raise ValueError('native diagnostic hash')
    rows=[];sources=[];witness=[]
    for ln in raw.read_text().splitlines():
        if ln.startswith('R58_COMMIT '):
            i,mask,different,count,o,f,noise=map(int,ln.split()[1:])
            rows.append(dict(poc=i,policy_mask=mask,has_source_delta=different,tus=count,display_delta_sse=o,
                         filtered_delta_sse=f,source_difference_sse=noise))
        elif ln.startswith('R58_SOURCE '):
            i,w,h,o,f,ss,n=map(int,ln.split()[1:]);sources.append(dict(poc=i,width=w,height=h,true_hash=o,
                    temporal_hash=f,source_sse=ss,differing_pixels=n))
        elif ln.startswith('R58_CHECK '):
            r,s,t,c,lam,mask,policy,choice=ln.split()[1:];num,den=float.fromhex(lam).as_integer_ratio()
            witness.append(' '.join(map(str,[r,s,t,c,num,den,mask,policy,choice])))
    if len(sources)!=m['pictures'] or not rows:raise ValueError('missing reference measurements')
    name=m['identity']['name'];control=a.preprocessed/name/'source.csv'
    if control.is_file():
        expected=list(csv.DictReader(control.open()))
        if len(expected)!=len(sources) or any(any(int(x[k])!=y[k] for k in y) for x,y in zip(expected,sources)):
            raise ValueError('preprocessing-only reference differs from the actual normal encoder')
    else:raise ValueError('missing independent temporal source preprocessing')
    wf=d/'reference_targets.txt';publish(wf,'\n'.join(witness)+'\n')
    lean=subprocess.check_output(['lake','env','lean','--run','CheckReferenceTarget.lean',str(wf.resolve())],cwd=ROOT/'lean',text=True).strip()
    write_csv(out/'targets.csv',rows);write_csv(out/'source.csv',sources)
    publish(out/'identity.json',json.dumps(dict(receipt=sha(rec),lean=lean,source=sha(raw),direct_preprocessing=sha(control),matched_native_source_frames=len(sources)),indent=2)+'\n')
if __name__=='__main__':main()
