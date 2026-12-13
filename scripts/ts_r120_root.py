#!/usr/bin/env python3
"""R114 fixed-path arithmetic for explicit component support preceding TS decisions."""
import argparse
from collections import Counter,defaultdict
from pathlib import Path
from ts_r20_window import sha
from ts_r85_fit import PRICE
from ts_r85_point import load
from ts_r99_prefix import records
from ts_r115_remainder import TRAIN
from ts_r118_selection import check_mirror_inputs,sample
from ts_r120_build import WORK


def histogram(data,cell=None):
    out=defaultdict(lambda:[0,0])
    last=prior=rank=0
    for e in records(data):
        poc,serial,c,depth,w,h,lim,enabled,sbt,bd,ip,si,seen,prev,ci,tid,merge,f,k,j,y,q,d=e
        if serial!=last:
            if serial<=last:raise ValueError('TU order')
            last=serial;prior=rank=0
        eligible=not si and not depth and enabled and not sbt and not bd and max(w,h)<=2**lim
        stage=(1+prior if c==0 else 3 if c==1 else 4+prior) if eligible else 0
        if not (0<=poc<=64 and c in range(3) and 1<=min(w,h) and lim<=5 and depth>=0 and
                all(t in (0,1) for t in [enabled,sbt,bd,ip,si,seen,prev,merge,y]) and f==1-ip and
                tid in range(6) and (c or 3)>rank and seen==prior and prev==int(c==2 and prior) and
                ci==((2 if c==2 else 1) if bd else prev) and not (c==0 and not ip and not depth and not seen)
                and k==stage and j in range(512) and q in range(512) and d==PRICE[q][y]-PRICE[j][y]):
            raise ValueError(f'inconsistent syntax {e} prior={prior} rank={rank}')
        if c:prior|=y
        rank=c or 3
        out[f,k+1,j][y]+=1
    if not out:raise ValueError('no CBF events')
    return out


def project(model,arm,f,k,j):
    if arm=='raw' or (f,k) not in model:return j
    return model[f,k][arm][j]


def read(name,work=WORK,arm='raw',model=None):
    check_mirror_inputs(work)
    return sample(name,work,arm,model,project_row=project,parse=histogram,label='R120 ')


def moments(events):
    sums=defaultdict(Counter)
    for e in records(events):
        poc,serial,c,depth,w,h,lim,enabled,sbt,bd,ip,si,seen,prev,ci,tid,merge,f,k,j,y,q,d=e
        if not k:continue
        sums[f,k,min(1,tid)].update(n=1,hits=y,p=2*j+1,a=y*(1023-2*j),b=(1-y)*(2*j+1),q15=PRICE[j][y])
    return sums


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    args=p.parse_args()
    for name in args.names:
        _,events,_=read(name,args.work.resolve())
        summary=defaultdict(Counter)
        for (f,k,t),values in moments(events).items():summary[f,k].update(values)
        print(' '.join('%s%d:%d/%d/%.1f'%('p' if f else 'i',k,v['n'],v['hits'],v['p']/1024)
                  for (f,k),v in sorted(summary.items())),flush=True)
