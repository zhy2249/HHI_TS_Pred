#!/usr/bin/env python3
"""Evaluate a finite list of delimited prefixes of one real full reference, using only its existing ongoing encode."""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from ts_r20_window import ROOT,sha
from ts_r76_prefix import source,NotYet


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--qp',type=int,required=True)
    p.add_argument('--milestones',nargs='+',type=int,required=True);p.add_argument('--versions',nargs='+',type=int,choices=(69,72),default=[69])
    p.add_argument('--root',type=Path,default=ROOT/'runs/ts_r69_full_validation');p.add_argument('--work',type=Path,default=ROOT/'runs/ts_r76')
    p.add_argument('--out',type=Path,required=True);p.add_argument('--max-hours',type=float,required=True);a=p.parse_args()
    if a.max_hours<=0 or len(a.milestones)>16 or not a.milestones or a.milestones!=sorted(set(a.milestones)) or min(a.milestones)<32:
        raise ValueError('expected a bounded, increasing list of representative prefix lengths')
    a.window=None;deadline=time.monotonic()+3600*a.max_hours;w=a.work.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    for n in a.milestones:
        for v in a.versions:
            label=f'full_{a.name}_q{a.qp}_p{n}';d=out/f'q{a.qp}_p{n}_v{v}';done=d/'identity.json'
            if done.is_file():
                m=json.loads(done.read_text());result=w/f'wire_{v}_compact'/label/'wire_m28.bin'
                if m['active_stream']!=sha(result) or m['capture']!=sha(w/label/'ok.json'):raise ValueError('registered prefix result changed')
                continue
            while True:
                if time.monotonic()>deadline:raise SystemExit('finite prefix observer reached its wall budget')
                try:stream,log,closed,decoder,sig,entry=source(a)
                except NotYet as err:raise SystemExit(f'no active or signed full source: {err}')
                if n>sig['frames']:raise ValueError('prefix exceeds registered full sequence')
                with log.open('rb') as fp:seen=sum(1 for line in fp if line.startswith(b'POC ') and line.endswith(b'\n'))
                if seen>=n:
                    cmd=[sys.executable,str(ROOT/'scripts/ts_r76_prefix.py'),'--root',str(a.root),'--work',str(w),'--name',a.name,'--qp',str(a.qp),
                        '--frames',str(n),'--version',str(v),'--compact',str(w/f'compact{v}'/'DecoderApp'),'--out',str(d)]
                    rc=subprocess.run(cmd).returncode
                    if rc==0:break
                    if rc!=3:raise SystemExit(rc)
                    if closed:raise ValueError('sealed full source lacks the declared hash boundary')
                time.sleep(min(40,max(1.,deadline-time.monotonic())))


if __name__=='__main__':main()
