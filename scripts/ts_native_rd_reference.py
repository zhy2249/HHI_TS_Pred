"""Read measured native final distortion and binary64 component lambdas, matched to a signed reference stream."""
import csv
import json
from pathlib import Path

from ts_r20_group_replay import ROOT
from ts_r20_window import sha
from ts_r31_report import arm


def original(name,stream):
    p=ROOT/'runs/ts_r31/windows'/name/'encode'
    if (p/'ok.json').is_file():
        m,w=arm(p)
        if m['identity']['reference']!=stream:raise ValueError('wrong R31 stream for native R/D')
        d={(int(v['poc']),int(v['component'])):int(v['sse']) for v in csv.DictReader((w/'frames.csv').open())}
        l={(int(v['poc']),c):float.fromhex(v[s]) for v in csv.DictReader((w/'lambda.csv').open()) for c,s in enumerate('YUV')}
        return d,l,'same-bitstream native R31'
    p=ROOT/'runs/ts_rd_extra'/name
    if (p/'ok.json').is_file():
        m=json.loads((p/'ok.json').read_text());w=p/m['attempt'];f=w/'native_rd.csv'
        if m['anchor']!=stream or sha(f)!=m['hashes']['native_rd.csv'] or sha(w/'stream.bin')!=stream:
            raise ValueError('wrong additional native R/D reference')
        d={};l={}
        for v in csv.DictReader(f.open()):
            k=int(v['poc']),int(v['component'])
            d[k]=int(v['sse']);l[k]=float.fromhex(v['lambda_hex'])
        if len(d)!=96:raise ValueError('incomplete additional R/D reference')
        return d,l,'same-bitstream native terminal shadow'
    return {},{},''
