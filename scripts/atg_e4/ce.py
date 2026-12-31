"""Frozen CE short-window design. Only exact names in the catalog can be reused."""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import fcntl
import json
import os
import sys
import subprocess
import time
import traceback
from evaluate import RUN,ROOT,DEFAULT,QPS,check,sha,evaluate
from native import trial

# A and B are non-overlapping 32-picture excerpts. Neither participated in fitting.
CE={'BasketballDrill':('C',64,384),'BQMall':('C',64,256),'PartyScene':('C',16,320),
    'RaceHorsesC':('C',32,128),'FourPeople':('E',96,352),'Johnny':('E',64,352),
    'KristenAndSara':('E',64,448)}
PROBES={('BQMall',64,32),('FourPeople',96,32)}
def key(s,k,q):return f'{s}_s{k}_q{q}'
def case(s,k,q):return f'LB_{s}_s{k}_f32_q{q}'
def archive(s,k,q):
    return (s,k) in (('BQMall',256),('FourPeople',352)) or (s=='RaceHorsesC' and k==128 and q!=22)

def plan():
    for idx in (2,1):
        for q in QPS:
            for s,conf in CE.items():
                yield s,conf[idx],q

def run(a,item):
    s,k,q=item
    tag=key(s,k,q)
    if archive(s,k,q):
        path=a.run/'verified/archive/d4'/tag
        data=json.loads((path/'result.json').read_text())
        check(data['checked'] and data['frames']==32 and data['depth']==4 and data['stream']==sha(path/'test.bin')
              and data['original']==sha(DEFAULT/tag/'Current.bin'),tag)
        print(time.ctime(),'archived check',tag,flush=True)
        return
    out=a.run/'ce'
    loc=out/case(s,k,q)
    dest=a.run/'verified/CE/d4'/tag
    cert=dest/'result.json'
    loc.mkdir(parents=True,exist_ok=True)
    with (loc/'lock').open('a') as guard:
        fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
        local_pair(a,item,tag,out,loc,dest,cert)

def local_pair(a,item,tag,out,loc,dest,cert):
    s,k,q=item
    for f in Path('/proc').glob('[0-9]*/cmdline'):
        try:
            if any(str(loc/f'd{d}/stream.bin').encode() in f.read_bytes().split(b'\0') for d in (0,4)):
                raise RuntimeError('encoder still running '+tag)
        except (FileNotFoundError,PermissionError,ProcessLookupError):pass
    if cert.exists() and cert.stat().st_size:
        data=json.loads(cert.read_text())
        check(data['original']==sha(loc/'d0/stream.bin') and data['stream']==sha(dest/'test.bin')
              and data['checked'] and data['native']==(item in PROBES),tag)
        print(time.ctime(),'verified reuse',tag,flush=True)
        return
    print(time.ctime(),'processing',tag,flush=True)
    for d in ([0,4] if item in PROBES else [0]):
        trial(['LB',s,k,32,q],d,a.bin,out,a.video)
    u=loc/'d0'
    native=None
    if item in PROBES:
        v=loc/'d4'
        check(sha(u/'audit.log')==sha(v/'audit.log'),'native audit '+tag)
        check(sha(u/'decode.yuv')==sha(v/'decode.yuv'),'native YUV '+tag)
        native=v/'stream.bin'
    evaluate(u/'stream.bin',u/'encode.log',32,4,dest,audit=u/'audit.log',native=native,run=a.run)
    subprocess.run(["sync","-f",dest],check=True)
    print(time.ctime(),'validated',tag,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--bin',type=Path,default=ROOT/'build/atg_e4-on/bin')
    ap.add_argument('--video',type=Path,default=Path.home()/'videos')
    ap.add_argument('--run',type=Path,default=RUN)
    ap.add_argument('--jobs',type=int,default=8)
    ap.add_argument('--key',nargs='*',default=[])
    ap.add_argument('--plan',action='store_true')
    a=ap.parse_args()
    items=[e for e in plan() if not a.key or key(*e) in a.key]
    check(len(items)==(len(a.key) or 56),'unknown window')
    if a.plan:
        for item in items:print(key(*item),'archive' if archive(*item) else ('pair' if item in PROBES else 'replay'))
        sys.exit(0)
    if not a.key:
        # Prioritize native pairs and expensive windows. Interleave QPs and contents on restart.
        items.sort(key=lambda it:(0 if it in PROBES else 1 if it[1]==CE[it[0]][2] else 2,it[2]))
    errors=[]
    with ThreadPoolExecutor(a.jobs) as pool:
        todo={pool.submit(run,a,it):it for it in items}
        for job in as_completed(todo):
            try:job.result()
            except Exception:
                errors.append(todo[job])
                traceback.print_exc()
    check(not errors,errors)
