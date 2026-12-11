#!/usr/bin/env python3
"""Run the application entry point at a frozen R66 operating point; verify full bytes, reconstruction and timing."""
import argparse
import csv
import json
import os
import resource
import subprocess
import tempfile
import time
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder


def cpu():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime


def run(n,tool,args):
    ref,base=read_arm(folder(n),'reference');frames=ref['signature']['frames'];d=args.work.resolve()/n/f'm{tool}'
    d.mkdir(parents=True,exist_ok=True);ok=d/'ok.json'
    enc=(args.bin/'EncoderApp').resolve();dec=(args.bin/'DecoderApp').resolve()
    expected=args.wire/n/f'wire_m{tool*4}.bin'
    inputs=dict(encoder=sha(enc),decoder=sha(dec),reference=sha(base/'stream.bin'),expected=sha(expected),mask=tool,frames=frames)
    if ok.exists():
        r=json.loads(ok.read_text())
        if r['inputs']!=inputs or any(sha(d/r['attempt']/k)!=v for k,v in r['files'].items()):raise ValueError('existing normal result differs')
        return r
    dest=Path(tempfile.mkdtemp(prefix='attempt_',dir=d));stream=dest/'stream.bin';cmd=list(ref['encode'])
    cmd[0]=str(enc);cmd[cmd.index('-b')+1]=str(stream)
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))};env[f'TS_R{args.version}_MODE']=str(tool)
    plan=dict(inputs=inputs,encode=cmd,decode=[str(dec),'-b',str(stream)],env={f'TS_R{args.version}_MODE':str(tool)},cwd=ref['cwd'],cpu=sorted(os.sched_getaffinity(0)))
    (dest/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    times={}
    for label,op in (('encode',cmd),('decode',plan['decode'])):
        with (dest/(label+'.log')).open('xb') as log,(dest/(label+'.stderr')).open('xb') as err:
            t=cpu();stamp=time.monotonic();subprocess.run(op,cwd=ref['cwd'],env=env,stdout=log,stderr=err,check=True,timeout=max(7200,frames*225))
            times[label+'_cpu']=cpu()-t;times[label+'_wall']=time.monotonic()-stamp
    md,rd=check_log(base/'encode.log',frames,False,False);own,partial=check_log(dest/'encode.log',frames,False,True)
    if check_log(dest/'decode.log',frames,True,True)[0]!=own or own!=md:raise ValueError('fixed quantization changed reconstructed pictures')
    if any(partial[i][1:]!=rd[i][1:] for i in rd):raise ValueError('chromatic PSNR differs')
    if sha(stream)!=inputs['expected']:raise ValueError('normal encoder does not match the independently recoded entire file')
    files={k:sha(dest/k) for k in ['encode.log','encode.stderr','decode.log','decode.stderr','stream.bin','plan.json']}
    bits=sum(int(v[0]) for v in rd.values());delta=8*(stream.stat().st_size-(base/'stream.bin').stat().st_size)
    row=dict(name=n,mask=tool,frames=frames,anchor_bits=bits,actual_delta_bits=delta,J_pct=100*delta/bits,matched_pictures=len(md),**times)
    r=dict(inputs=inputs,attempt=dest.name,files=files,output=row)
    receipt=dest/'receipt.json';receipt.write_text(json.dumps(r,indent=2)+'\n');os.link(receipt,ok)
    return r


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--mode',nargs='+',type=int,choices=range(8),default=[7])
    p.add_argument('--version',type=int,choices=(66,69,72),default=66)
    p.add_argument('--bin',type=Path,required=True);p.add_argument('--wire',type=Path,default=ROOT/'runs/ts_r66/wire')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=True);rows=[];ids=[]
    for n in args.names:
        for m in args.mode:
            r=run(n,m,args);rows.append(r['output']);ids.append(dict(name=n,mask=m,receipt=sha(args.work/n/f'm{m}'/'ok.json')))
    write_csv(out/'points.csv',rows);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
