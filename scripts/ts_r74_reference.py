#!/usr/bin/env python3
"""Compare a previous-picture union bit plane with every actual spatial byte-grid query."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r61_reference import build
from ts_r62_zero import instrument as gates


def instrument(name,src):
    src=gates(name,src)
    if name=='CABACReader':
        key='TsR61::Scope temporalAmplitude(tu,compID);'
        if src.count(key)!=1:raise ValueError('missing coded-block scope')
        src=src.replace(key,'TsR74::Scope temporalAmplitude(tu,compID);')
    return '#define TS_R74_AUDIT 1\n'+src


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args();w=a.work.resolve();out=a.out.resolve();w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    if not (w/'DecoderApp').exists():build(a.build.resolve(),w,instrument)
    rows=[];points=[];ids=[]
    for n in a.names:
        m,ref=read_arm(folder(n),'reference');frames=m['signature']['frames'];d=w/n;d.mkdir(exist_ok=True);log=d/'decode.log'
        with log.open('w') as fp:proc=subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],stdout=fp,stderr=subprocess.PIPE,text=True,check=True)
        if check_log(log,frames,True,True)[0]!=check_log(ref/'encode.log',frames,False,False)[0]:raise ValueError('different real gate history')
        samples=[];data=[]
        for ln in proc.stderr.splitlines():
            if ln.startswith('R74_V '):samples.append(ln[6:])
            if ln.startswith('R74_P '):
                i,f,num,sites,words,nz,narrow,zero=map(int,ln.split()[1:]);data.append(dict(name=n,poc=i,role=f,queries=num,sites=sites,words=words,ones=nz,narrow=narrow,all_zero=zero))
        rows+=data
        for role in range(3):
            z=[v for v in data if v['role']==role];counts={k:sum(v[k] for v in z) for k in ('queries','sites','words','ones','narrow','all_zero')}
            points.append(dict(name=n,role=('skip_union','root_union','mark_current')[role],**counts,sites_per_word=counts['sites']/max(1,counts['words'])))
        file=d/'masks.txt';publish(file,'\n'.join(samples)+'\n');proof=subprocess.check_output(['lake','env','lean','--run','CheckSupportWords.lean',str(file)],cwd=ROOT/'lean',text=True).strip()
        ids.append(dict(name=n,stream=sha(ref/'stream.bin'),decoder=sha(w/'DecoderApp'),hash=sha(log),native_trace=hashlib.sha256(proc.stderr.encode()).hexdigest(),frames=frames,lean=proof))
    write_csv(out/'pictures.csv',rows);write_csv(out/'points.csv',points);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
