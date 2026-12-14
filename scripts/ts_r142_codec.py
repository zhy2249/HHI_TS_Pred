#!/usr/bin/env python3
"""Recompute every R142 production transition (including inactive states) from prior R136 traces in Lean."""
import argparse
import csv
import gzip
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_r99_prefix import records
from ts_r113_bet import MANTISSA
from ts_r139_breaks import PRICE
from ts_r142_observe import WORK,REV
from ts_target_scope import role


def audit(dirs,out):
    sources={};rows=[];names=set()
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        witness=Path(tmp)/'stream'
        with witness.open('x') as fp:
            for a,b in PRICE:print(0,a,b,file=fp)
            print(1,*MANTISSA,file=fp)
            for folder in dirs:
                meta=load(folder/'identity.json')
                sources[str(folder.relative_to(ROOT))]=sha(folder/'identity.json')
                if meta['native']!=sha(WORK/'native/identity.json'):raise ValueError('different build')
                with (folder/'paired.csv').open() as stream:stats={r['name']:r for r in csv.DictReader(stream)}
                for name,s in meta['receipts'].items():
                    if name in names or role('RA',name.split('_')[1]) not in ('primary','supplementary'):
                        raise ValueError('overlap or unapproved group')
                    names.add(name)
                    signed,live=verify(WORK/'fixed/v142'/name)
                    control,base=verify(WORK/'fixed/v136'/name)
                    if (signed['frames'] not in (33,65) or signed['inputs']['source']!=control['inputs']['source'] or
                        any(sha(path.parent/'ok.json')!=s[str(v)]['mirror'] for v,path in [(142,live),(136,base)])):
                        raise ValueError('changed input')
                    with (live/'pictures.csv').open() as stream:order=[int(x['poc']) for x in csv.DictReader(stream)]
                    old=records(gzip.decompress((base/'borders.gz').read_bytes()).decode())
                    new=records(gzip.decompress((live/'mixture.gz').read_bytes()).decode())
                    print(2,file=fp)
                    index=-1;pos={p:i for i,p in enumerate(order)}
                    n=active=changed=delta=0
                    for a,b in zip(old,new,strict=True):
                        if b[:9]!=a[:9] or b[9]!=a[-2] or b[-3]!=a[-3] or pos[b[0]]<index:
                            raise ValueError('order, incoming row or bit mismatch')
                        index=pos[b[0]]
                        # Incoming state, probability and label belong to the
                        # independently regenerated R136 path. Other fields
                        # are checked by Lean against production R142.
                        print(3,*a[:9],a[-2],*b[10:14],a[-3],*b[-2:],file=fp)
                        n+=1;active+=int(b[11]!=a[-2]);changed+=int(b[-2]!=a[-2]);delta+=b[-1]
                    point=stats[name]
                    if ((n,changed,delta)!=(int(point['events']),int(point['changed']),int(point['delta'])) or
                        delta!=signed['delta_q15']-control['delta_q15']):raise ValueError('changed price')
                    rows.append(dict(name=name,n=n,active=active,changed=changed,delta=delta,
                                     signature=s['142']['mirror']))
        test=subprocess.check_output(['lake','env','lean','--run','CheckBorderCodec.lean',str(witness)],
                                     cwd=ROOT/'lean',text=True).strip()
        expected=f'windows={len(rows)} '+' '.join(f'{k}={sum(r[k] for r in rows)}' for k in ('n','active','changed','delta'))
        if test!=expected:raise ValueError(test)
        proof=sha(witness)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',rows)
    code=ROOT/'source/Lib/CommonLib'
    receipt=dict(source=REV,evidence=sources,checked=test,proof=proof,checker=sha(ROOT/'lean/CheckBorderCodec.lean'),
        lean=sha(ROOT/'lean/TSPred/BorderCodec.lean'),headers={n:sha(code/(n+'.h')) for n in
        ('TsTemporal','TsTemporalEvidence','TsForcedBreak','TsTemporalHistory','TsBorderOdds')},
        scope='Direct production state replay, including bypass. Counts are work totals, not rate estimates.')
    publish_text(out/'identity.json',json.dumps(receipt,indent=2)+'\n')
    print(test)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dirs',nargs='+',type=Path)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit([x.resolve() for x in a.dirs],a.out.resolve())
