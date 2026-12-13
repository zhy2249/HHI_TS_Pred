#!/usr/bin/env python3
"""A held bitstream, two ordinary decoder executables, warmed crossover on one CPU."""
import argparse
import json
import os
from pathlib import Path
import statistics

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r82_speed import compare
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r92_gate import WORK as R92
from ts_r92_validate import receive

WORK=ROOT/'runs/ts_r95'


def timed(name,work):
    _,folder=receive(name)
    m,_,sig,pics,_=paired(name,'r82')
    stream=folder/'r92.bin'
    arms={}
    for label,base in [('prior',R92),('table',WORK)]:
        exe=base/'native/DecoderApp'
        if sha(exe)!=load(exe.parent/'identity.json')['programs'][exe.name]:
            raise ValueError(f'{label} program identity')
        arms[label]=(exe,stream,'r82',True)
    ids=dict(affinity=sorted(os.sched_getaffinity(0)),boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
             stream=sha(stream),programs={k:sha(v[0]) for k,v in arms.items()})
    dest=work/name
    dest.mkdir(exist_ok=True,parents=True)
    publish_text(dest/'identity.json',json.dumps(ids,indent=2)+'\n')
    ab=('prior','table')
    ba=ab[::-1]
    rows=compare(name,pics,arms,work,[ab,ab,ba,ba,ab,ba,ab,ab,ba])
    blocks={}
    for row in rows:
        spot=dest/str(row['block'])
        rec=load(spot/'checked.json')
        log=spot/rec['attempt']/(row['arm']+'.log')
        if ('TS R92 decoder compiled=1 enabled=1' not in log.read_text()
              or row['boot']!=ids['boot'] or row['frames']!=sig['frames']):
            raise ValueError('SPS, length or boot mismatch')
        blocks.setdefault(row['block'],{})[row['arm']]=row['cpu']
    ratios=[100*x['table']/x['prior'] for x in blocks.values()]
    new=sum(x['table'] for x in blocks.values())
    base=sum(x['prior'] for x in blocks.values())
    summary=dict(name=name,frames=len(pics),pairs=len(blocks),prior_s=base,table_s=new,
                 ratio=100*new/base,median=statistics.median(ratios),wins=sum(x<100 for x in ratios),
                 minimum=min(ratios),maximum=max(ratios))
    print(name,round(summary['ratio'],3),summary['wins'],flush=True)
    return summary,rows,ids


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK/'timing')
    a=p.parse_args()
    if len(a.names)!=len(set(a.names)) or len(os.sched_getaffinity(0))!=1:
        p.error('pin a single logical CPU and use unique short samples')
    windows=[];timings=[];sources={}
    for name in a.names:
        row,paired_rows,sources[name]=timed(name,a.work)
        windows.append(row);timings.extend(paired_rows)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'points.csv',windows)
    write_csv(a.out/'pairs.csv',timings)
    publish_text(a.out/'identity.json',json.dumps(sources,indent=2)+'\n')


if __name__=='__main__':
    main()
