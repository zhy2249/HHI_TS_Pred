#!/usr/bin/env python3
"""Balanced four-way decoder timing. Use the same CPU, executable, ALF and reconstruction."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import statistics

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import sha
from ts_r82_speed import compare
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r89_probe import WORK as PREV
from ts_r92_gate import WORK
from ts_r92_validate import receive


def orders():
    labels=('Current','R82','R89','R92')
    # Four rotations of the Williams order balance position and directed adjacency.
    one=[tuple(labels[(x+i)%4] for x in (0,1,3,2)) for i in range(4)]
    assert all(set(column)==set(labels) for column in zip(*one))
    assert len(Counter((a,b) for row in one for a,b in zip(row,row[1:])))==12
    return [labels,*one,*reversed(one)]


def benchmark(name,work,collect=False):
    m,cur,sig,md,rd=paired(name,'reference')
    b,ctrl,sig2,images,old=paired(name,'r82')
    if sig!=sig2 or md!=images or any(rd[k][1:]!=old[k][1:] for k in rd):
        raise ValueError('different trajectories')
    exe=WORK/'native/DecoderApp'
    _,v89=verify(PREV/'wire'/name)
    _,v92=receive(name)
    arms=dict(Current=(exe,cur/'stream.bin','current',True),R82=(exe,ctrl/'stream.bin','r82',True),
              R89=(exe,v89/'r89.bin','r82',True),R92=(exe,v92/'r92.bin','r82',True))
    ids=dict(cpu=sorted(os.sched_getaffinity(0)),boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
             decoder=sha(exe),streams={k:sha(v[1]) for k,v in arms.items()})
    dest=work/name
    if collect:
        archived=load(dest/'identity.json')
        if (any(ids[k]!=archived[k] for k in ('cpu','decoder','streams')) or
               any(not (dest/str(i)/'checked.json').is_file() for i in range(len(orders())))):
            raise ValueError('archived timing identity or block coverage mismatch')
        ids=archived
    else:
        dest.mkdir(exist_ok=True,parents=True)
        publish_text(dest/'identity.json',json.dumps(ids,indent=2)+'\n')
    rows=compare(name,md,arms,work,orders())
    blocks={}
    for r in rows:
        block=dest/str(r['block'])
        meta=load(block/'checked.json')
        label=r['arm']
        version=0 if label=='Current' else int(label[1:])
        text=(block/meta['attempt']/(label+'.log')).read_text()
        if r['boot']!=ids['boot'] or any(
            f'TS R{v} decoder compiled=1 enabled={int(version>=v)}' not in text for v in (85,86,87,89,92)):
            raise ValueError('wrong SPS or boot')
        blocks.setdefault(r['block'],{})[label]=r['cpu']
    ratios=[]
    for ref in ['Current','R82','R89']:
        rates=[100*t['R92']/t[ref] for t in blocks.values()]
        den=sum(t[ref] for t in blocks.values())
        num=sum(t['R92'] for t in blocks.values())
        ratios.append(dict(name=name,frames=len(md),pairs=len(blocks),reference=ref,candidate_seconds=num,
                       reference_seconds=den,ratio=100*num/den,median=statistics.median(rates),low=min(rates),high=max(rates)))
    print(name,[round(x['ratio'],3) for x in ratios],flush=True)
    return ids,rows,ratios


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK/'timing')
    p.add_argument('--collect',action='store_true',help='use only complete signed blocks from their recorded boot')
    a=p.parse_args()
    if len(os.sched_getaffinity(0))!=1 or len(a.names)!=len(set(a.names)):
        p.error('pin one CPU and select distinct windows')
    ids={};records=[];pairs=[]
    for name in a.names:
        ids[name],rows,summary=benchmark(name,a.work,a.collect)
        records.extend(rows);pairs.extend(summary)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'timing.csv',records)
    write_csv(a.out/'pairs.csv',pairs)
    publish_text(a.out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':
    main()
