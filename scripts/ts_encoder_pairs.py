#!/usr/bin/env python3
"""Audit matched, reversed encoder timings from one boot and their sampled background load."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import statistics

from ts_durable_result import publish_text
from ts_r20_window import ROOT,sha
from ts_r85_point import verify,load
from ts_resource_watch import DEFAULT,records


def audit(version,folders):
    times={'cpu':Counter(),'wall':Counter()}
    workload=[];common=None
    for d,order in zip(folders,(('candidate','control'),('control','candidate')),strict=True):
        obj=load(d/'identity.json')
        key,=obj['checks']
        label=obj['checks'][key]
        shared={k:label[k] for k in ('boot','core','build','streams','revision')}
        shared['case']=key
        if common is None:
            common=shared
            samples=records(DEFAULT/shared['boot']/'samples.jsonl')
        if not obj['encode'] or common!=shared or tuple(label['order'])!=order or len(shared['core'])!=1:
            raise ValueError('incompatible arms or order')
        with (d/'pairs.csv').open() as fp:
            pairs=list(csv.DictReader(fp))
        if tuple(t['arm'] for t in pairs)!=order:raise ValueError('order mismatch')
        for p in pairs:
            arm=p['arm']
            target=ROOT/'runs'/f'ts_r{version}'/d.name/key/arm
            m,path=verify(target)
            if (m['boot']!=shared['boot'] or m['affinity']!=shared['core'] or p['name']!=key or
                m['outputs']['stream.bin']!=shared['streams'][arm] or (path/'checkpoints').exists() or
                sha(target/'ok.json')!=label[arm] or p['boot']!=m['boot']):
                raise ValueError('wrong signature or restored encoder')
            for metric,v in times.items():
                t=m['times']['encode'][metric]
                if t<=0 or t!=float(p[metric]):raise ValueError('mismatched time')
                v[arm]+=t
            group=target.relative_to(ROOT/'runs').as_posix()
            chosen=[(s,t) for s in samples for t in s['tasks'].values()
                    if t['job']==group and t['kind']=='EncoderApp']
            cpus=[t['cpu_pct'] for s,t in chosen if t.get('cpu_pct') is not None]
            if not cpus:raise ValueError('no samples')
            workload.append(dict(run=d.name,arm=arm,samples=len(chosen),
                cpu_pct=round(statistics.median(cpus),2),peak_mib=max(t['peak_mib'] for s,t in chosen),
                min_available_mib=min(s['available_mib'] for s,t in chosen),
                max_encoders=max(s['encoders'] for s,t in chosen),
                compiler_samples=sum(s['compilers']>0 for s,t in chosen),
                decoding_samples=sum(s['decoders']>0 for s,t in chosen),
                image_samples=sum(bool(s['open_image_writers']) for s,t in chosen)))
    return dict(**common,samples=workload,**times,
             **{k+'_pct':100*v['candidate']/v['control'] for k,v in times.items()},
             scope='Same ordinary build and hardware thread, matched stream hashes. Background overlap is sampled.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('version',type=int)
    p.add_argument('folders',type=Path,nargs=2)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    data=audit(a.version,a.folders)
    publish_text(a.out,json.dumps(data,indent=2)+'\n')
    print(data['cpu_pct'],data['wall_pct'])
