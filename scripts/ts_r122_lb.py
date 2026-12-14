#!/usr/bin/env python3
"""Check frozen low-delay streams against the current R122-capable receiver, using the approved set of 32-frame points."""
import argparse
import csv
import json
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import verify,load
from ts_r96_fixed import replay
from ts_r96_lb import registration
from ts_r122_observe import WORK
from ts_target_scope import GROUPS

BASE=ROOT/'docs/experiments/results/r114_budget/lb_ce7'


def audit(old,out,version=122):
    work=WORK.parent/f'ts_r{version}'
    checks=tuple(v for v in (85,86,87,89,92,100,102,109,114,122,123,126,131,136,142) if v<=version)
    archive=old/'docs/experiments/results/r82_target/normal_receiver/identity.json'
    entries={x['name']:x for x in load(archive)['points']}
    with (BASE/'points.csv').open() as fp:approved=list(csv.DictReader(fp))
    if len(approved)!=33 or len({p['name'] for p in approved})!=33:raise ValueError('incomplete panel')
    rows=[]
    for entry in approved:
        key=entry['name'];seq=entry['sequence']
        if GROUPS[seq] not in 'BCE' or GROUPS[seq]!=entry['group'] or int(entry['frames'])!=32:
            raise ValueError('wrong profile')
        name=f"LB_{seq}_s{entry['start']}_n32_q{entry['qp']}"
        prior=None if name==key else registration(old,entries[key])
        m,path=replay(name,82,work/'native/DecoderApp',work/'fixed',prior is not None,prior)
        if m['inputs']['reference_receipt']!=entry['reference'] or m['outputs']['stream.bin']!=entry['r82']:
            raise ValueError('different original or different R82 stream')
        pics=check_log(path/'decode.log',32,True,True)[0]
        log=(path/'decode.log').read_text()
        if (pics!=check_log(path/'current.log',32,True,True)[0] or len(pics)!=32 or
            any(f'TS R{v} decoder compiled=1 enabled=0' not in log for v in checks)):
            raise ValueError('unexpected decoder profile or reconstruction')
        rows.append(dict(name=name,group=entry['group'],r82=entry['r82'],matched=len(pics),
                         enabled=0,receipt=sha(path.parent/'ok.json')))
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'receiver.csv',rows)
    meta=dict(panel=sha(BASE/'points.csv'),source=sha(archive),program=sha(work/'native/identity.json'),
             cases=len(rows),frames=sum(x['matched'] for x in rows),scope=f'Current decisions, R82 byte match, independent R{version} decoder with RA tools inactive')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(meta)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--old',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--version',type=int,choices=(122,123,126,131,136,142),default=122)
    a=p.parse_args()
    audit(a.old.resolve(),a.out.resolve(),a.version)
