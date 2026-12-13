#!/usr/bin/env python3
"""Crossover of Current, R82 and R85 on the same uninstrumented R85 decoder build."""
import argparse
import itertools
import json
import os
from pathlib import Path
import statistics

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import sha
from ts_r82_speed import compare
from ts_r85_point import load,verify
from ts_r85_probe import AREA
from ts_r85_verify import paired


def measure(name,exe,work):
    anchor,orig,refsig,pics,psnr=paired(name,'reference')
    before,old,base_sig,expected,rd=paired(name,'r82')
    if refsig!=base_sig or pics!=expected or any(rd[k][1:]!=psnr[k][1:] for k in rd):
        raise ValueError('different R82 and reference decisions')
    which=AREA/'wire'/name
    mirror,wire=verify(which)
    rx,_=verify(which/'received')
    if rx['inputs']['decoder']!=sha(exe) or rx['inputs']['wire']!=sha(which/'ok.json'):
        raise ValueError('different receiving program')
    arms={'Current':(exe,orig/'stream.bin','current',True),
          'R82':(exe,old/'stream.bin','r82',True),'R85':(exe,wire/'r85.bin','r82',True)}
    orders=[tuple(arms),*itertools.permutations(arms)]
    registration=dict(decoder=sha(exe),streams={k:sha(v[1]) for k,v in arms.items()},
                      cpu=sorted(os.sched_getaffinity(0)),boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip())
    if len(registration['cpu'])!=1:
        raise ValueError('pin exactly one CPU')
    folder=work/name
    folder.mkdir(exist_ok=True,parents=True)
    publish_text(folder/'identity.json',json.dumps(registration,indent=2)+'\n')
    rows=compare(name,expected,arms,work,orders)
    by_block={}
    for r in rows:
        rec=load(folder/str(r['block'])/'checked.json')
        text=(folder/str(r['block'])/rec['attempt']/(r['arm']+'.log')).read_text()
        if ('TS R85 decoder compiled=1 enabled='+str(int(r['arm']=='R85'))) not in text:
            raise ValueError('SPS version mismatch')
        if r['boot']!=registration['boot']:
            raise ValueError('cross-boot timing')
        by_block.setdefault(r['block'],{})[r['arm']]=r['cpu']
    result=[]
    for arm,ref in [('R85','Current'),('R82','Current'),('R85','R82')]:
        x=[b[arm] for b in by_block.values()]
        y=[b[ref] for b in by_block.values()]
        ratios=[100*a/b for a,b in zip(x,y)]
        result.append(dict(name=name,arm=arm,reference=ref,pairs=len(x),cpu=sum(x),baseline=sum(y),
                      ratio=100*sum(x)/sum(y),median=statistics.median(ratios),low=min(ratios),high=max(ratios)))
    print(name,[round(v['ratio'],3) for v in result],flush=True)
    return registration,rows,result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=AREA/'timing')
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args()
    rows=[];ratios=[];ids={}
    for n in a.names:
        ids[n],r,s=measure(n,AREA/'native/DecoderApp',a.work)
        rows.extend(r);ratios.extend(s)
    a.out.mkdir(parents=True,exist_ok=True)
    write_csv(a.out/'measured.csv',rows)
    write_csv(a.out/'ratios.csv',ratios)
    publish_text(a.out/'identity.json',json.dumps(ids,indent=2)+'\n')
