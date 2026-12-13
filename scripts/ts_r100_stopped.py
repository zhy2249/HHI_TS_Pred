#!/usr/bin/env python3
"""Stop the R99 cumulative predictor at the first nonzero TS flag. All other arithmetic is shared."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r85_point import verify
from ts_r99_build import patch,WORK as PREVIOUS
from ts_r99_prefix import run,records,M,TRAIN

WORK=ROOT/'runs/ts_r100'


def stop(raw,trace):
    src=patch(raw,trace)
    path=ROOT/'scripts/ts_r99_prefix.h'
    header=insert_once(path.read_text(),'score+=int(bit)*1024-(2*j+1);','if (!seen) score+=int(bit)*1024-(2*j+1);')
    return insert_once(src,f'#include "{path}"',header.replace('#pragma once',''))


def build(work):
    dest=work/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=stop,build=ROOT/'build/r95')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',ROOT/'scripts/ts_r99_prefix.h',Path(__file__),ROOT/'lean/TSPred/StoppedInnovation.lean']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')


def decompose(name,work,old_k,new_k):
    m0,p0=verify(PREVIOUS/f'k{old_k}'/name)
    m1,p1=verify(work/f'k{new_k}'/name)
    if m0['inputs']['fixed']!=m1['inputs']['fixed']:raise ValueError('different input streams')
    def read(p):
        return records(gzip.decompress((p/'rows.gz').read_bytes()).decode())
    a=Counter()
    for prior,current in zip(read(p0),read(p1),strict=True):
        i,h,s,j,b,_,_=prior
        if (i,h,j,b)!=(current[0],current[1],current[3],current[4]):
            raise ValueError('different bin sequence or input row')
        if i==0:stopped=0
        r=1024*b-2*j-1
        if current[2]!=stopped:raise ValueError('different stopped state')
        if not h:
            stopped+=r
            continue
        w=(2*j+1)*(1023-2*j)
        a['u_first']+=stopped*r
        a['u_tail']+=(s-stopped)*r
        a['v_first']+=stopped*stopped*w
        a['v_tail']+=(s-stopped)**2*w
        a['v_cross']+=2*stopped*(s-stopped)*w
        a['events']+=1
    if (a['u_first']+a['u_tail']!=m0['statistics']['u'] or a['u_first']!=m1['statistics']['u'] or
        a['v_first']+a['v_cross']+a['v_tail']!=m0['statistics']['v'] or a['v_first']!=m1['statistics']['v']):
        raise ValueError('moment decomposition mismatch')
    return dict(name=name,**a,r99_q15=m0['statistics']['delta_q15'],r100_q15=m1['statistics']['delta_q15'],
                r99_bits=m0['arithmetic']['total'],r100_bits=m1['arithmetic']['total'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='*')
    p.add_argument('--build',action='store_true')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    if a.build:build(a.work.resolve())
    if a.names:
        if not a.out:p.error('need a fresh output folder')
        run(a.names,a.work.resolve(),a.out.resolve(),stopped=True)
        old=json.loads((ROOT/'docs/experiments/results/r99_prefix/first/identity.json').read_text())['fit']['k']
        new=json.loads((a.out/'identity.json').read_text())['fit']['k']
        rows=[decompose(n,a.work.resolve(),old,new) for n in dict.fromkeys([*TRAIN,*a.names])]
        write_csv(a.out/'attribution.csv',rows)
