#!/usr/bin/env python3
"""One signed support-density slope centered within each R85 class and grid area."""
import json
from collections import defaultdict
from pathlib import Path
import argparse
from ts_durable_result import publish_text
from ts_r20_window import ROOT,sha
from ts_r85_point import load
from ts_r85_fit import TRAIN,PRICE
from ts_r86_boundary import WORK as EDGE,BASE,observations,adjust
from ts_r99_prefix import fit,M

WORK=ROOT/'runs/ts_r103'


def group(adj,l,r):
    if adj:return 0 if r==0 else 3 if l else 1
    return 0 if not l+r else 6 if l and r else 5


def terms(adj,l,r,n):
    g=group(adj,l,r)
    d=2*n if g==6 else n
    return (g,n),(1024*(r if adj else l+r)+d//2)//d


def training(name,mass):
    for e,base,signals,_ in observations(name):
        if not e.dl or e.dl!=e.dr:continue
        j=adjust(mass,base,signals[-1])
        yield (int(e.dl==1),e.left,e.right,e.w*e.h,j,e.bit)


def moments(samples):
    buckets=defaultdict(lambda:[0,0])
    for a,l,r,n,j,b in samples:
        idx,z=terms(a,l,r,n)
        if not idx[0]:continue
        p=2*j+1
        v=p*(1024-p)
        buckets[idx][0]+=v*z
        buckets[idx][1]+=v
    centres={key:(h+w//2)//w for key,(h,w) in buckets.items()}
    u=v=0
    for a,l,r,n,j,b in samples:
        idx,z=terms(a,l,r,n)
        score=z-centres.get(idx,z)
        p=2*j+1
        u+=score*(1024*b-p)
        v+=score**2*p*(1024-p)
    return centres,fit([dict(u=u,v=v)])


def freeze(work):
    info=EDGE/'model/identity.json'
    model=load(info)
    if model['prior']!=sha(BASE) or tuple(model['training'])!=TRAIN:raise ValueError('wrong edge fit')
    data=[list(training(n,model['masses'][-1])) for n in TRAIN]
    centres,(u,v,k)=moments(data[0]+data[1])
    if max(key[1] for key in centres)>1024:raise ValueError('grid larger than 128x128')
    result=dict(training=TRAIN,u=u,v=v,k=k,centres=[[g,n,z] for (g,n),z in sorted(centres.items())],
            separate=[moments(d)[1][-1] for d in data],counts=list(map(len,data)),r86=sha(info),
            inputs=[sha(EDGE/'edge'/n/'ok.json') for n in TRAIN])
    work.mkdir(exist_ok=True,parents=True)
    publish_text(work/'model.json',json.dumps(result,indent=2)+'\n')
    print(u,v,k,result['separate'],len(centres),result['counts'])
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    freeze(p.parse_args().work.resolve())
