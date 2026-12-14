#!/usr/bin/env python3
"""Verify two uninstrumented low-delay encodes against the signed 32-frame R82 payloads."""
import argparse
import csv
import json
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import sha
from ts_r85_point import verify,load,require_profile,params
from ts_r142_observe import WORK,REV
from ts_r142_macro import RESULT
from ts_target_scope import GROUPS,role

CASES=(('BQMall',256),('Johnny',560))


def audit(videos,out):
    native=load(WORK/'native/identity.json')
    if native['revision']!=REV or native['audit']:raise ValueError('unexpected program')
    with (RESULT/'lb_ce7/receiver.csv').open() as f:panel={r['name']:r for r in csv.DictReader(f)}
    rows=[]
    for seq,start in CASES:
        if role('LB',seq)!='primary':raise ValueError('not LB primary')
        name=f'LB_{seq}_s{start}_n32_q37'
        fixed,prior=verify(WORK/'fixed/v82'/name)
        writer,folder=verify(WORK/'lb_normal'/name/'candidate')
        signature=writer['signature']
        _,flags,inputs=params(seq,'LB',32,start,37,videos)
        if (signature['role']!='candidate' or signature['configuration']!='LB' or
            signature['programs']!=native['programs'] or signature['revision']!=REV or
            signature['frames']!=32 or signature['qp']!=37 or signature['start']!=start or
            signature['inputs']!=inputs or signature['flags']!=flags or signature['sequence']!=seq):
            raise ValueError('different normal profile')
        if (fixed['inputs']['version']!=82 or sha(prior.parent/'ok.json')!=panel[name]['receipt'] or
            fixed['outputs']['stream.bin']!=panel[name]['r82'] or
            writer['outputs']['stream.bin']!=panel[name]['r82'] or
            writer['vcl_log_bits']!=fixed['base_bits']+fixed['delta']):
            raise ValueError('R82 stream changed')
        require_profile(folder,'LB',142)
        pics,rd=check_log(folder/'encode.log',32,False,True)
        for path in (folder/'decode.log',prior/'decode.log',prior/'current.log'):
            if check_log(path,32,True,True)[0]!=pics:raise ValueError('different frames')
        if sum(int(x[0]) for x in rd.values())!=writer['vcl_log_bits']:raise ValueError('different rate')
        rows.append(dict(name=name,group=GROUPS[seq],frames=len(pics),base_bits=fixed['base_bits'],
            bits=writer['vcl_log_bits'],vs_current=fixed['delta'],vs_r82=0,bitstream=writer['outputs']['stream.bin'],
            prior=panel[name]['receipt'],writer=sha(folder.parent/'ok.json')))
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'points.csv',rows)
    meta=dict(source=REV,program=sha(WORK/'native/identity.json'),panel=sha(RESULT/'lb_ce7/receiver.csv'),
        decoder_cases=len(rows),frames=sum(r['frames'] for r in rows),stream_equal=True,
        scope='Normal LB short output identity at two QP37 windows. No timing comparison or new BD-Rate estimate.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(meta)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--videos',type=Path,default=Path.home()/'videos')
    a=p.parse_args()
    audit(a.videos.resolve(),a.out.resolve())
