#!/usr/bin/env python3
"""Balanced normal-decoder crossover for the sign contribution and the complete temporal candidate."""
import argparse
import collections
import json
import math
import os
import resource
import socket
import statistics
import subprocess
import time
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder


def schedule(n):
    seed=[0]
    for i in range(1,n):seed.append((i+1)//2 if i%2 else n-i//2)
    design=[[(j+k)%n for j in seed] for k in range(n)]
    if n%2:design+=[r[::-1] for r in list(design)]
    if any(len({r[j] for r in design})!=n for j in range(n)):raise ValueError('position not balanced')
    pairs=collections.Counter((a,b) for r in design for a,b in zip(r,r[1:]))
    if len(pairs)!=n*(n-1) or len(set(pairs.values()))!=1:raise ValueError('predecessor not balanced')
    return design


def cpu():
    u=resource.getrusage(resource.RUSAGE_CHILDREN)
    return u.ru_utime+u.ru_stime


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--active',required=True,type=Path)
    p.add_argument('--wire',type=Path,default=ROOT/'runs/ts_r69/wire');p.add_argument('--other',type=Path);p.add_argument('--other-wire',type=Path)
    p.add_argument('--cycles',type=int,choices=(1,2,3,4),default=3);p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();w=a.work.resolve();out=a.out.resolve();w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    affinity=sorted(os.sched_getaffinity(0))
    if len(affinity)!=1 or bool(a.other)!=bool(a.other_wire):raise ValueError('one CPU and matched optional comparison stream directory required')
    env={k:v for k,v in os.environ.items() if not k.startswith(('HHI_R','TS_'))};rows=[];summaries=[]
    for n in a.names:
        m,b=read_arm(folder(n),'reference');frames=m['signature']['frames'];ref=Path(m['decode'][0]);raw=b/'stream.bin'
        md,_=check_log(b/'encode.log',frames,False,False)
        arms=[('official',ref,raw),('compiled_off',a.active,raw),('amplitude_gate',a.active,a.wire/n/'wire_m24.bin'),('all',a.active,a.wire/n/'wire_m28.bin')]
        if a.other:arms.append(('other_all',a.other,a.other_wire/n/'wire_m28.bin'))
        paths={arm:(exe.resolve(),stream.resolve(),sha(exe),sha(stream)) for arm,exe,stream in arms}
        orders=schedule(len(arms));planned=[list(range(len(arms))),*(orders*a.cycles)]
        for trial,order in enumerate(planned):
            for position,selector in enumerate(order):
                arm=arms[selector][0];exe,stream,program,stream_id=paths[arm];d=w/n/f'{trial}_{position}';d.mkdir(parents=True,exist_ok=True);ok=d/'ok.json';log=d/'decode.log'
                sig=dict(name=n,trial=trial,position=position,arm=arm,cpu=affinity[0],host=socket.gethostname(),program=program,stream=stream_id,frames=frames)
                if ok.exists():
                    v=json.loads(ok.read_text())
                    if v['signature']!=sig or sha(log)!=v['log']:raise ValueError('different historical timing result')
                    row=v['row']
                else:
                    with log.open('w') as output:
                        t=cpu();start=time.monotonic();subprocess.run([str(exe),'-b',str(stream)],stdout=output,stderr=subprocess.STDOUT,env=env,check=True)
                        elapsed=time.monotonic()-start;u=cpu()-t
                    if check_log(log,frames,True,arm!='official')[0]!=md:raise ValueError('timing decoded a different picture')
                    row=dict(name=n,trial=trial,position=position,arm=arm,cpu=u,wall=elapsed)
                    publish(ok,json.dumps(dict(signature=sig,row=row,log=sha(log)),indent=2)+'\n')
                if trial:rows.append(row)
        for test in [t[0] for t in arms[1:]]:
            bases=['official']+(['amplitude_gate'] if test=='all' else [])+(['all'] if test=='other_all' else [])
            for refname in bases:
                vals={arm:[r['cpu'] for r in rows if (r['name'],r['arm'])==(n,arm)] for arm in (refname,test)}
                log=[math.log(b/a) for a,b in zip(vals[refname],vals[test])];geo=statistics.mean(log)
                se=statistics.stdev(log)/math.sqrt(len(log))
                summaries.append(dict(name=n,base=refname,test=test,pairs=len(log),sum_cpu_ratio=100*sum(vals[test])/sum(vals[refname]),
                     geometric_ratio=100*math.exp(geo),median_paired_ratio=100*math.exp(statistics.median(log)),
                     within_run_normal_low=100*math.exp(geo-1.96*se),within_run_normal_high=100*math.exp(geo+1.96*se)))
    write_csv(out/'times.csv',rows);write_csv(out/'summary.csv',summaries)
    publish(out/'identity.json',json.dumps(dict(affinity=affinity,host=socket.gethostname(),cycles=a.cycles,design='position and directed predecessor balanced; one warmup excluded'),indent=2)+'\n')


if __name__=='__main__':main()
