#!/usr/bin/env python3
"""Test the retained conditional tables on real R123 arithmetic, including end-of-picture and escaping fees."""
import argparse
import csv
import json
from pathlib import Path

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import sha
from ts_r85_point import load
from ts_r99_prefix import records
from ts_r125_neighbour import evaluate
from ts_r126_envelope import PREV,read,derive


def replay(data,tables,source,out,arms):
    signed=load(source/'identity.json')
    if not signed['checked'].startswith('active='):raise ValueError('missing Lean certificate')
    with (source/'points.csv').open() as f:
        expected={(x['name'],x['arm']):x for x in csv.DictReader(f)}
    rows=[]
    for n,(old,payload,hist) in data.items():
        for arm in arms:
            spec=expected[n,arm]
            pt,text,h=evaluate(n,PREV,arm,tables[arm])
            if spec['source']!=old or pt['delta_q15']!=int(spec['delta']) or pt['changed']!=int(spec['changed']) or h!=hist:
                raise ValueError('changed point')
            for prev,live in zip(records(payload),records(text),strict=True):
                if (live[:-2]!=prev[:-2] or live[-2]!=tables[arm][live[3]][live[18]][live[-4]]):
                    raise ValueError('C++ looked up a different row')
            rows.append(pt)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',rows)
    result=dict(origin=sha(source/'identity.json'),prices=sha(source/'points.csv'),arms=list(arms),
          scope='Unmodified R123 decisions and original header. Direct output accounting only, no new receiver.')
    publish_text(out/'identity.json',json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    data=read(a.names)
    models,tables=derive(data)
    replay(data,tables,a.source,a.out,('ordered','positive_envelope'))
