#!/usr/bin/env python3
"""Validate the archived 32-frame LB control and the frozen R82 streams before using group results."""
import argparse
from collections import Counter
import csv
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess

from ts_durable_result import publish_text
from ts_fixed_workbook_analysis import CLASSES
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha,SOURCE
from ts_r82_speed import registered_stream,check_log
from ts_r85_point import load,verify
from ts_r85_ledger import quality
from ts_r89_bridge import curves
from ts_r92_gate import WORK as CANDIDATE
from ts_r96_fixed import replay,WORK


@lru_cache(None)
def media_digest(file):
    return sha(file)


def registration(old,entry):
    name=entry['name']
    streams,expected=registered_stream(old,entry)
    if len(expected)!=32:
        raise ValueError('not a 32-picture anchor')
    base=streams['current'].parent
    meta,folder=verify(base.parent)
    if base!=folder:
        raise ValueError('different attempt in archive')
    original=meta['signature']
    if original['role']!='reference' or original['anchor']!=SOURCE or original['frames']!=32 or original['env']:
        raise ValueError('unregistered anchor')
    programs={}
    files={}
    for path,h in original['identity'].items():
        p=Path(path)
        if media_digest(p)!=h:
            raise ValueError('changed input '+path)
        if p.name in ('EncoderApp','DecoderApp'):
            programs[p.name]=h
        else:
            files[p.name]=h
    if len(files)!=3 or not all(sha(ROOT/'scripts/HHI测试cfg/LBeu'/path)==files[Path(path).name]
                for path in ('cfg/encoder_lowdelay_nx2High.cfg','cfg/per-sequence/'+original['sequence']+'.cfg')):
        raise ValueError('incompatible LB inputs')
    flags=meta['encode']
    if int(flags[flags.index('-f')+1])!=32 or int(flags[flags.index('-q')+1])!=original['qp'] or (
            '--FrameSkip='+str(original['start'])) not in flags:
        raise ValueError('unexpected anchor window')
    sig={**original,'revision':original['anchor'],'programs':programs,'configuration':'LB'}
    _,rd=check_log(base/'encode.log',32,False,False)
    return ({**meta,'signature':sig,'file_bytes':streams['current'].stat().st_size,
             'vcl_log_bits':sum(int(v[0]) for v in rd.values())},base,base.parent/'ok.json',streams['r82'])


def check(old,entry):
    full=registration(old,entry)
    ref,folder,receipt,r82=full
    s=ref['signature']
    name=entry['name']
    n=f"LB_{s['sequence']}_s{s['start']}_n32_q{s['qp']}"
    observed,path=replay(n,82,CANDIDATE/'native/DecoderApp',WORK,True,full)
    _,rd=check_log(folder/'encode.log',32,False,False)
    rate,yuv=quality(folder,32,rd)
    cf=ROOT/'scripts/HHI测试cfg/LBeu/cfg/per-sequence'/(s['sequence']+'.cfg')
    fps=int(re.search(r'^\s*FrameRate\s*:\s*(\d+)',cf.read_text(),re.M)[1])
    bits=sum(int(x[0]) for x in rd.values())
    value=bits*fps/32000
    if abs(rate-value)>0.000051:
        raise ValueError('mismatched current bitrate')
    if (path/'stream.bin').read_bytes()!=r82.read_bytes():
        raise ValueError('archived R82 integrity')
    with (path/'pictures.csv').open() as fp:
        sps=sum(int(t['sps']) for t in csv.DictReader(fp))
    return dict(name=name,sequence=s['sequence'],group=CLASSES[s['sequence']],start=s['start'],frames=32,
                qp=s['qp'],fps=fps,Current=value,**yuv,R82=(bits+observed['delta'])*fps/32000,
                R82pred=(bits+observed['delta_q15']/32768+sps)*fps/32000,
                reference=sha(receipt),r82=sha(r82),checked=sha(path.parent/'ok.json'))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--old',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args()
    rows=[];witness=[]
    old=a.old.resolve()
    for entry in load(old/'docs/experiments/results/r82_target/normal_receiver/identity.json')['points']:
        name=entry['name']
        if name.startswith('full_') or load(old/'runs/ts_r82/wire'/name/'wire.json')['frames']!=32:
            continue
        rows.append(check(old,entry))
    if len(rows)!=29:
        raise ValueError('original 29 short windows incomplete')
    estimates=list(curves([x for x in rows if x['group'] in 'BCE'],witness,('R82pred','R82')))
    if not estimates:raise ValueError('no complete curves')
    a.out.mkdir(exist_ok=True,parents=True)
    proof=a.out/'integrals.txt'
    publish_text(proof,'\n'.join(witness)+'\n')
    checked=subprocess.check_output(['lake','env','lean','--run','CheckFixedQuality.lean',str(proof.resolve())],
                                   cwd=ROOT/'lean',text=True).strip()
    if checked!=f'shared_quality_PCHIP_curves={3*len(estimates)}':
        raise ValueError('PCHIP count differs')
    write_csv(a.out/'points.csv',rows)
    write_csv(a.out/'curves.csv',estimates)
    publish_text(a.out/'identity.json',json.dumps(dict(counts=Counter(x['group'] for x in rows),
                 checked=checked,scope='archived LB 32 only; 2 class D controls excluded from curves',
                 witness=sha(proof)),indent=2)+'\n')
