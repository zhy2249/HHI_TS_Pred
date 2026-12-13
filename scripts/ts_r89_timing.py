#!/usr/bin/env python3
"""Balanced RA timing using one binary, identical ALF and three different SPS types."""
import argparse
import itertools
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
from ts_r89_probe import WORK
from ts_r89_wire import receive


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK/'timing')
    a=p.parse_args()
    if len(os.sched_getaffinity(0))!=1:
        p.error('pin one CPU')
    rows=[];pairs=[];ids={}
    exe=WORK/'native/DecoderApp'
    for name in a.names:
        receive(name)
        m,current,sig,pics,rd=paired(name,'reference')
        m2,ctrl,orig,images,yuv=paired(name,'r82')
        if sig!=orig or pics!=images or any(rd[k][1:]!=yuv[k][1:] for k in rd):
            raise ValueError('unmatched reference')
        _,trial=verify(WORK/'wire'/name)
        arms=dict(Current=(exe,current/'stream.bin','current',True),R82=(exe,ctrl/'stream.bin','r82',True),
                  R89=(exe,trial/'r89.bin','r82',True))
        folder=a.work/name
        folder.mkdir(parents=True,exist_ok=True)
        ids[name]=dict(cpu=sorted(os.sched_getaffinity(0)),boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
                       decoder=sha(exe),streams={key:sha(v[1]) for key,v in arms.items()})
        publish_text(folder/'identity.json',json.dumps(ids[name],indent=2)+'\n')
        results=compare(name,pics,arms,a.work,[tuple(arms),*itertools.permutations(arms)])
        times={}
        for t in results:
            unit=folder/str(t['block'])
            text=(unit/load(unit/'checked.json')['attempt']/(t['arm']+'.log')).read_text()
            if ids[name]['boot']!=t['boot'] or any(
                    f"TS R{ver} decoder compiled=1 enabled={int(t['arm']=='R89')}" not in text
                    for ver in (85,86,87,89)):
                raise ValueError('wrong SPS or different boot')
            times.setdefault(t['block'],{})[t['arm']]=t['cpu']
        rows.extend(results)
        for ref in ('Current','R82'):
            v=[100*x['R89']/x[ref] for x in times.values()]
            total=sum(x['R89'] for x in times.values())
            base=sum(x[ref] for x in times.values())
            pairs.append(dict(name=name,reference=ref,frames=len(pics),pairs=len(v),R89_s=total,baseline_s=base,
                              ratio=100*total/base,median=statistics.median(v),low=min(v),high=max(v)))
        print(name,'vs Current',pairs[-2]['ratio'],'vs R82',pairs[-1]['ratio'],flush=True)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'timing.csv',rows)
    write_csv(a.out/'pairs.csv',pairs)
    publish_text(a.out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':
    main()
