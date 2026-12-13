#!/usr/bin/env python3
"""Read short-window progress from real codec processes, immutable receipts and closed checkpoint metadata."""
import argparse
import fcntl
import json
import os
from pathlib import Path

from ts_native_checkpoint import recoverable, load_json
from ts_r85_point import verify
from ts_resource_watch import ROOT, DEFAULT, bootid, summary, linux_sample, records


def read_progress():
    sample=linux_sample()
    rows={}
    for key,data in sample['tasks'].items():
        pid=key.split('/')[0]
        try:
            folder=Path(os.readlink('/proc/'+pid+'/fd/1')).parent
            if data['kind']=='DecoderApp' or not (folder/'encode.log').is_file():
                continue
            if not folder.is_relative_to(ROOT/'runs'):
                continue
            content=(folder/'encode.log').read_bytes().splitlines()
            rows.setdefault(folder,[]).append(dict(pid=int(pid),elapsed_cpu=data['cpu_s'],
                resident_mib=data['rss_mib'],peak_mib=data['peak_mib'],pocs=sum(t.startswith(b'POC ') for t in content)))
        except (FileNotFoundError,ProcessLookupError,PermissionError):
            continue
    return rows


def status(root,all_points):
    live=read_progress()
    out=[]
    accepted=0
    for lock in sorted(root.glob('*/*/.lock')):
        case=lock.parent
        item=dict(case=str(case.relative_to(root)),lock_held=False)
        with lock.open('rb') as f:
            try:
                fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB)
            except BlockingIOError:
                item['lock_held']=True
        if (case/'ok.json').is_file():
            rec,_=verify(case)
            if rec['signature']['frames'] not in {'LB':(32,),'RA':(33,65)}[rec['signature']['configuration']]:
                raise ValueError('out-of-scope receipt')
            accepted+=1
            if not all_points:continue
            item['bytes']=rec['file_bytes']
        item['attempts']=[]
        for step in sorted(case.glob('attempt_*')):
            sessions=recoverable(step)
            row=dict(attempt=step.name,live=live.get(step,[]))
            if sessions:
                img=sessions[-1]
                m=load_json(img/'ok.json')
                row.update(latest=img.name,stored=m['recorded_pictures'],size_mib=round((img/m['image']).stat().st_size/2**20,2))
            if sessions or row['live']:item['attempts'].append(row)
        out.append(item)
    return dict(boot=bootid(),verified=accepted,cases=out)


def snapshot(directory):
    m=summary(directory)
    if not m:raise ValueError('no monitoring samples')
    samples=records(directory/'samples.jsonl')
    e=records(directory/'checkpoints.jsonl')
    m.update(span_s=round(samples[-1]['mono']-samples[0]['mono'],1),
             last_cpu_pct=samples[-1]['cpu_pct'],last_open_image_writers=samples[-1]['open_image_writers'],
             last_pressure_full_10=samples[-1]['pressure_full_10'],last_event=e[-1] if e else None)
    return m


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--points',type=Path,default=ROOT/'runs/ts_r85/points')
    parser.add_argument('--all',action='store_true')
    parser.add_argument('--boot',help='print only the resource summary for this boot or "current"')
    opt=parser.parse_args()
    if opt.boot:
        data=snapshot(DEFAULT/(bootid() if opt.boot=='current' else opt.boot))
    else:
        data=status(opt.points.resolve(),opt.all)
    print(json.dumps(data,indent=2))
