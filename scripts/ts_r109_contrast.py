#!/usr/bin/env python3
"""Calibrate the certain-amplitude-one complement inside nonzero-neighbour TS contexts."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_window import ROOT,sha
from ts_r20_results import write_csv
from ts_r85_fit import PRICE,TRAIN
from ts_r85_point import load
from ts_r108_bounds import reader,records,WORK as PRIOR
from ts_r109_build import WORK

ANCHOR=ROOT/'docs/experiments/results/r108_bounds/first/identity.json'


def learn(data):
    hist=[[512,512],[512,512]]
    for payload in data:
        for e in records(payload):
            if not e[6] or e[8]==1 or not max(e[4:6]):continue
            p=2*e[12]+1
            hist[int(e[8]==2)][1-e[9]]+=1024-p if e[9] else p
    return hist


def paired(name,payload,low,high,work,fp):
    base,_,a=payload
    small,_,b=reader(name,[512,512],work,low)
    both,_,c=reader(name,high,work,low)
    if both['delta_q15']!=small['delta_q15']+base['delta_q15']:raise ValueError('fractional attribution failed')
    n=0
    print(1,int(name in TRAIN),file=fp)
    for u,v,w in zip(records(a),records(b),records(c),strict=True):
        if u[:13]!=v[:13] or u[:13]!=w[:13] or u[14:16]!=v[14:16] or u[14:16]!=w[14:16]:
            raise ValueError('different coefficient order or original context')
        if not u[6]:continue
        n+=int(not u[8] and max(u[4:6])>0)
        print(u[4],u[5],u[8],u[9],u[12],v[13],u[13],w[13],file=fp)
    result=dict(name=name,training=int(name in TRAIN),frames=base['frames'],anchor_bits=base['anchor_bits'],
                gt1=base['gt1'],eligible_low=n,eligible_high=base['certain'])
    for arm,row in [('low',small),('high',base),('both',both)]:
        for k in ['changed','delta_q15','renorm','flush','escape','total','receipt']:
            result[arm+'_'+k]=row[k]
    result['interaction_bits']=both['total']-base['total']-small['total']
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    opt=p.parse_args()
    area=opt.work.resolve()
    for f in [area,PRIOR]:
        if any(sha(Path(k))!=v for k,v in load(f/'mirror/build.json').items()):raise ValueError('unregistered program')
    prior=load(ANCHOR)
    if tuple(prior['training'])!=TRAIN:raise ValueError('training windows changed')
    dev={n:reader(n,prior['mass'],PRIOR) for n in TRAIN}
    low,high=learn([v[2] for v in dev.values()])
    if high!=prior['mass']:raise ValueError('high-class training changed')
    rows=[]
    with tempfile.TemporaryDirectory(dir=area) as tmp:
        path=Path(tmp)/'proof'
        with path.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            print(2,*low,*high,file=fp)
            for n in dict.fromkeys([*TRAIN,*opt.names]):
                source=dev[n] if n in dev else reader(n,high,PRIOR)
                rows.append(paired(n,source,low,high,area,fp))
        response=subprocess.check_output(['lake','env','lean','--run','CheckRankContrast.lean',str(path)],
                                         cwd=ROOT/'lean',text=True).strip()
        fields=['gt1','eligible_low','low_delta_q15','high_delta_q15','both_delta_q15']
        n,l,a,b,c=[sum(r[t] for r in rows) for t in fields]
        if response!=f'events={n} low={l} low_q15={a} high_q15={b} both_q15={c}':
            raise ValueError(response)
        witness=sha(path)
    out=opt.out
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',rows)
    publish_text(out/'identity.json',json.dumps(dict(training=TRAIN,low=low,high=high,
        separate={n:learn([record[2]]) for n,record in dev.items()},observer=sha(area/'mirror/DecoderApp'),
        source=sha(ANCHOR),witness=witness,checked=response,checker=sha(ROOT/'lean/CheckRankContrast.lean'),
        scope='two disjoint native rank classes; fixed R100 header only, no assigned candidate syntax'),indent=2)+'\n')
    print(response)
