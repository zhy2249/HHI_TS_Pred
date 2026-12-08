"""Resume named finite R16 stages in idle slots on the six-core local experiment host."""
import argparse
import importlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import run_stage
from run_stage import ROOT

POOLS = ({0,2}, {4,6}, {8,10})


def free_slots(owned):
    slots=[2,2,2]
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            pid=int(proc.name)
            if os.getpgid(pid) in owned or Path(os.readlink(proc/'exe')).name!='EncoderApp':
                continue
            aff=os.sched_getaffinity(pid)
            for i,cpu in enumerate(POOLS):
                if aff <= cpu:
                    slots[i]-=1
        except (FileNotFoundError,ProcessLookupError,PermissionError):
            continue
    return slots


def set_threads(group, mask):
    # Linux affinity is per thread. A batch ThreadPool worker creates the next encoder.
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            if os.getpgid(int(proc.name))!=group:
                continue
            for thread in (proc/'task').iterdir():
                tid=int(thread.name)
                if os.sched_getaffinity(tid)!=mask:
                    os.sched_setaffinity(tid,mask)
        except (FileNotFoundError,ProcessLookupError):
            continue


def signal_group(pid, sig):
    try:
        os.killpg(pid,sig)
    except ProcessLookupError:
        pass


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest',type=Path,required=True,help='ordered names, sealed flag, at most four stages')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--wait-for',type=Path,nargs='*',default=[])
    p.add_argument('--hours',type=float,default=8)
    args=p.parse_args()
    if not 0<args.hours<=10 or not set.union(*POOLS)<=os.sched_getaffinity(0):
        p.error('requires a bounded budget and the local CPU topology')
    deadline=time.monotonic()+args.hours*3600
    active, assigned, stopped, complete = {}, {}, set(), set()
    folder=args.output.resolve()
    registered=set(run_stage.STAGES)
    try:
        while time.monotonic()<deadline:
            if any(not f.is_file() for f in args.wait_for):
                time.sleep(4)
                continue
            plan=json.loads(args.manifest.read_text())
            names=plan['stages']
            if not set(names)<=registered:
                registered=set(importlib.reload(run_stage).STAGES)
            if (not 1<=len(names)<=4 or len(set(names))!=len(names) or not set(names)<=registered or
                    not (set(active)|complete)<=set(names) or not isinstance(plan['sealed'],bool)):
                raise ValueError('invalid finite stage assignment')
            for name,job in list(active.items()):
                rc=job.poll()
                if rc is not None:
                    if rc: raise subprocess.CalledProcessError(rc,job.args)
                    complete.add(name)
                    del active[name]
                    del assigned[name]
                    stopped.discard(name)
                    print(time.strftime('%T'),'completed',name,flush=True)
            if set(names)==complete and plan['sealed']:
                return
            slots=free_slots({job.pid for job in active.values()})
            for name in names:
                if name in complete:continue
                last=assigned.get(name)
                i=last if last is not None and slots[last]>0 else max(range(len(slots)),key=slots.__getitem__)
                if slots[i]<=0:
                    if name in active and name not in stopped:
                        signal_group(active[name].pid,signal.SIGSTOP);stopped.add(name)
                        print(time.strftime('%T'),'suspended',name,flush=True)
                    continue
                slots[i]-=1
                if name not in active:
                    command=['taskset','-c',','.join(map(str,sorted(POOLS[i]))),sys.executable,
                             ROOT/'scripts/ts_r16/run_stage.py',name,'--jobs','1','--output',folder]
                    with (folder/(name+'_spare_encode.log')).open('a') as log:
                        active[name]=subprocess.Popen(command,cwd=ROOT,start_new_session=True,
                                                     stdout=log,stderr=subprocess.STDOUT)
                    print(time.strftime('%T'),'started',name,'CPU',sorted(POOLS[i]),flush=True)
                set_threads(active[name].pid,POOLS[i])
                if name in stopped:
                    signal_group(active[name].pid,signal.SIGCONT);stopped.remove(name)
                    print(time.strftime('%T'),'resumed',name,'CPU',sorted(POOLS[i]),flush=True)
                assigned[name]=i
            time.sleep(1)
        raise TimeoutError(f'local compute budget expired, completed {sorted(complete)}')
    finally:
        for job in active.values():
            if job.poll() is None:
                signal_group(job.pid,signal.SIGCONT)
                signal_group(job.pid,signal.SIGTERM)


if __name__=='__main__':
    main()
