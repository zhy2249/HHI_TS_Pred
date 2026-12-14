#!/usr/bin/env python3
"""Verify symmetric tilts against closed R135 rows on the same packed R131 streams."""
import argparse
import csv
import json
from pathlib import Path
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import sha
from ts_r85_point import load
from ts_r135_joint import SOURCE,index
from ts_r135_wire import WORK,frozen,replay,match
from ts_r136_symmetric import KEYS,header,measure,verify,project


def audit(source,out):
    _,m=frozen()
    initial=load(SOURCE/'r136_symmetric/c9/identity.json')
    with (source/'points.csv').open() as fp:prior={(r['name'],r['arm']):r for r in csv.DictReader(fp)}
    names=list(dict.fromkeys(n for n,_ in prior))
    base=load(source/'identity.json')
    if base['source']!=initial['base'] or base['mirror']!=sha(WORK/'mirror/build.json') or not names:
        raise ValueError('different R135 wire')
    points=[];rows=[]
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'trace'
        with path.open('x') as f:
            tabs=header(f,m['tables'])
            if tabs!=initial['equivalent']:raise ValueError('different symmetric calibration')
            for name in names:
                ref,_,seq=replay(name,'raw',m['tables']['raw'])
                if ref['receipt']!=prior[name,'raw']['receipt']:raise ValueError('wrong control')
                events=match(name,seq)
                r=measure(f,name,events,m)
                rows.append(r)
                for arm in KEYS:
                    label='symmetric_'+arm
                    s,txt,trace=replay(name,label,tabs[arm])
                    before=prior[name,arm]
                    if (trace!=seq or r[arm]!=int(before['delta_q15']) or r[label]!=s['delta_q15']
                        or ref['base_q15']!=s['base_q15'] or s['renorm']+s['flush']+s['escape']!=s['total']):
                        raise ValueError('different R135 data or wrong shifted row')
                    for line in txt.splitlines():
                        l,t,k,j,y,q,_=map(int,line.split()[-7:])
                        if q!=project(j,m['tables'][arm][index(l,t,k)]):raise ValueError('native tilt mismatch')
                    s.update(prior=int(before['prior']),previous=int(before['total']),
                             extra_bits=s['total']-int(before['total']),extra_q15=s['delta_q15']-r[arm])
                    points.append(s)
        info=verify(path,rows)
    info.update(control=sha(source/'identity.json'),raw=sha(source/'points.csv'),
        method=sha(SOURCE/'r136_symmetric/c9/identity.json'),
        scope='R131 fixed header and decisions. New arithmetic payloads only. No independently decoded new version.')
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',points);write_csv(out/'prices.csv',rows)
    publish_text(out/'identity.json',json.dumps(info,indent=2)+'\n')
    print(info['checked'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.source.resolve(),a.out.resolve())
