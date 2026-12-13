#!/usr/bin/env python3
"""Extend a signed local RA panel. Never start an encoder, estimate a new slope or use a diagnostic sequence."""
import argparse
from pathlib import Path

from ts_r20_window import sha
from ts_r85_point import load,verify
from ts_r85_probe import AREA
from ts_r96_fixed import replay
from ts_r120_root import read
from ts_r121_shape import measure
from ts_r122_shift import evaluate,raw,INPUT
from ts_r122_report import PRIOR,SHAPE,SHIFT,report
from ts_target_scope import role


def extend(name):
    ref,folder=verify(AREA/'points'/name/'reference')
    s=ref['signature']
    if (s['configuration']!='RA' or s['role']!='reference' or s['frames'] not in (33,65)
            or role('RA',s['sequence']) not in ('primary','supplementary') or
            name!=f"RA_{s['sequence']}_s{s['start']}_n{s['frames']}_q{s['qp']}"):
        raise ValueError('invalid short RA set')
    anchor=sha(folder.parent/'ok.json')
    for v in (82,109,114):
        m,_=replay(name,v,PRIOR/'native/DecoderApp',PRIOR/'fixed',False)
        if m['inputs']['reference_receipt']!=anchor:raise ValueError('mismatched anchor')
    _,base,_=read(name)
    models=load(SHAPE/'identity.json')['models']
    for phase in ('raw','level_mix'):
        pt,text,_=measure(name,INPUT,phase,models)
        if phase=='raw' and base!=text:raise ValueError('R120 vs R121 input discrepancy')
    stream,receipt=raw(name)
    if receipt!=pt['receipt']:raise ValueError('level branch signature changed')
    slopes=load(SHIFT/'identity.json')['slopes']
    groups=evaluate(name,stream,slopes)
    if sum(x['level'] for x in groups)!=pt['delta_q15']:raise ValueError('old price differs')
    return sum(x['fixed'] for x in groups)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    forecast=extend(a.name)
    print('before production replay',forecast,flush=True)
    report([a.name],a.out.resolve())
    import csv
    with (a.out/'paired.csv').open() as fp:row,=list(csv.DictReader(fp))
    if int(row['delta'])!=forecast:raise ValueError('different exposure charge')
