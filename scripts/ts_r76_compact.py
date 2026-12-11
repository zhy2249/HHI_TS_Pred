#!/usr/bin/env python3
"""Build the bounded-state, two-output native arithmetic mirror for long official streams."""
import argparse
import json
from pathlib import Path
from ts_r20_group_replay import ROOT
from ts_r20_results import publish
from ts_r20_window import sha
from ts_r48_wire import compile_probe


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--version',type=int,choices=(69,72),required=True)
    p.add_argument('--work',required=True,type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);done=w/'identity.json'
    if done.is_file():
        m=json.loads(done.read_text())
        if m['version']!=a.version or sha(w/'DecoderApp')!=m['program']:raise ValueError('compact mirror identity changed')
        return
    compile_probe(a.build.resolve(),w,'joint_online' if a.version==69 else 'joint_reduced',compact=True)
    publish(done,json.dumps(dict(version=a.version,program=sha(w/'DecoderApp'),sources={k:sha(w/k) for k in ('Reader.cpp','Bin.cpp','TrQuant.cpp')},
        scope='two actual streams, bounded sign events until CTU reconstruction, constant-size diagnostic picture counters'),indent=2)+'\n')


if __name__=='__main__':main()
