#!/usr/bin/env python3
"""Balanced single-core decoder timing on independently verified R48 and retrained streams."""
import argparse
import csv
import itertools
import json
import os
import platform
import resource
import statistics
import subprocess
import time
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import folder


def cpu():
    x=resource.getrusage(resource.RUSAGE_CHILDREN)
    return x.ru_utime+x.ru_stime


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--wire',type=Path,default=ROOT/'runs/ts_r48/wire')
    p.add_argument('--mask',type=int,default=12,help='verified wire mask for the tested stream')
    p.add_argument('--active',type=Path,default=ROOT/'build/r48-native/bin/DecoderApp')
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if len(os.sched_getaffinity(0))!=1:raise ValueError('set a single fixed CPU before comparing decoder time')
    result=[];points=[];identities=[];orders=list(itertools.permutations(('reference','off','active')))
    for name in a.names:
        receipt,ref=read_arm(folder(name),'reference');official=Path(receipt['decode'][0])
        frames=int(receipt['signature']['frames']);md,_=check_log(ref/'encode.log',frames,False,False);control=ref/'stream.bin';alt=a.wire/name/f'wire_m{a.mask}.bin'
        arms={'reference':(official,control),'off':(a.active,control),'active':(a.active,alt)}
        for i,order in enumerate([('reference','off','active'),*orders]):
            for k,arm in enumerate(order):
                exe,stream=arms[arm];op=w/f'{name}_{i}_{k}_{arm}.log'
                with op.open('xb') as f:
                    st=cpu();sw=time.monotonic()
                    subprocess.run([str(exe),'-b',str(stream)],stdout=f,stderr=subprocess.STDOUT,check=True)
                    wall=time.monotonic()-sw;t=cpu()-st
                if md!=check_log(op,frames,True,arm!='reference')[0]:raise ValueError('unmatched decoder trace')
                if i:result.append(dict(name=name,period=i,order=k,arm=arm,user_sys=t,wall=wall,log_sha=sha(op)))
        for base in ('reference','off'):
            ratios=[];walls=[];u=v=0.
            for i in range(1,7):
                r=[x for x in result if x['name']==name and x['period']==i]
                m=next(x for x in r if x['arm']==base);n=next(x for x in r if x['arm']=='active')
                ratios.append(100*n['user_sys']/m['user_sys']);walls.append(100*n['wall']/m['wall'])
                u+=n['user_sys'];v+=m['user_sys']
            points.append(dict(name=name,baseline=base,pairs=len(ratios),sum_cpu_ratio=100*u/v,median_cpu_ratio=statistics.median(ratios),
                min_cpu_ratio=min(ratios),max_cpu_ratio=max(ratios),median_wall_ratio=statistics.median(walls)))
        identities.append(dict(name=name,official=sha(official),active=sha(a.active),reference_stream=sha(control),tested_stream=sha(alt)))
    write_csv(out/'timings.csv',result);write_csv(out/'points.csv',points)
    publish(out/'identity.json',json.dumps(dict(cpu=sorted(os.sched_getaffinity(0)),platform=platform.platform(),sources=identities,
        scope='32-picture diagnostic decode only, six balanced permutations after warmup'),indent=2)+'\n')


if __name__=='__main__':main()
