#!/usr/bin/env python3
"""Pair causal residual edge innovations at the identical R82 skip tokens, holding R85 fixed."""
import argparse
import gzip
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT, sha
from ts_r85_fit import PRICE, TRAIN, data, project
from ts_r85_mirror import mirror
from ts_r85_point import verify,load
from ts_r85_probe import AREA
from ts_r86_probe import WORK,EDGE

BASE=ROOT/'docs/experiments/results/r85_bracket/fit/identity.json'
KINDS=('first','both','last')


def observations(name):
    rec,ev=data(AREA/'observed',name)
    meta,path=verify(WORK/'edge'/name)
    if meta['inputs']['receipt']!=sha(AREA/'observed'/name/'ok.json'):
        raise ValueError('mismatched observations')
    mass=load(BASE)['masses']
    rows=[]
    for e,t in zip(ev,EDGE.iter_unpack(gzip.decompress((path/'edges.gz').read_bytes())),strict=True):
        poc,x,y,w,h,ctx,k,row,bit,l,a,ls,ts=t
        if (poc,x,y,w,h,ctx,row,bit)!=(e.poc,e.x,e.y,e.w,e.h,e.ctx,e.row,e.bit):
            raise ValueError('desynchronized boundary observations')
        near=sum(v&1 for v in (l,a) if v>=0)-k
        far=sum(v>>1 for v in (l,a) if v>=0)-k
        rows.append((e,project(mass,e),[near,near+far,far],(l if l>=0 else 4,a if a>=0 else 4,k)))
    return rows


def fit(items):
    masses=[[512,512] for _ in KINDS]
    for e,j,signals,_ in items:
        for i,d in enumerate(signals):
            if d:
                up=bool(e.bit)==(d>0)
                masses[i][0 if up else 1]+=1023-2*j if e.bit else 2*j+1
    return masses


def adjust(m,j,d):
    if d==0 or m[0]<=m[1]:
        return j
    a,b=m if d>0 else m[::-1]
    y=a*(2*j+1)
    return 512*y//(y+b*(1023-2*j))


def study(names,out,training=False,wire=False):
    records={n:observations(n) for n in names}
    info=WORK/'model/identity.json'
    if training:
        if tuple(names)!=TRAIN or wire:
            raise ValueError('training scope')
        masses=fit(v for items in records.values() for v in items)
    else:
        frozen=load(info)
        if frozen['prior']!=sha(BASE) or sorted(frozen['training'])!=sorted(TRAIN):
            raise ValueError('unexpected training sources')
        masses=frozen['masses']
    results=[];certs=[];choices={}
    with tempfile.TemporaryDirectory(dir=WORK) as w:
        f=Path(w)/'pairs'
        with f.open('x') as log:
            for a,b in masses:
                print(0,a,b,file=log)
            for name,items in records.items():
                choices[name]=[]
                for e,j,ds,shape in items:
                    qs=[adjust(m,j,d) for d,m in zip(ds,masses)]
                    choices[name].append(qs)
                    print(1,int(training),*shape,j,e.bit,*qs,file=log)
                for i,kind in enumerate(KINDS):
                    pairs=[(x[2][i],PRICE[q[i]][x[0].bit]-PRICE[x[1]][x[0].bit]) for x,q in zip(items,choices[name])]
                    results.append(dict(name=name,rule=kind,events=len(items),triggered=sum(d!=0 for d,_ in pairs),
                               negative=sum(c for d,c in pairs if d<0),positive=sum(c for d,c in pairs if d>0),
                               delta_q15=sum(c for _,c in pairs)))
        response=subprocess.check_output(['lake','env','lean','--run','CheckEdgeEvidence.lean',str(f)],
                                         cwd=ROOT/'lean',text=True).strip()
        count=sum(map(len,records.values()))
        if response!=f'events={count} alternatives={count*3}':
            raise ValueError(response)
        certs.append(dict(lean=response,digest=sha(f),model=sha(ROOT/'lean/TSPred/EdgeEvidence.lean')))
    if out:
        out.mkdir(exist_ok=True,parents=True)
        write_csv(out/'points.csv',results)
        publish_text(out/'identity.json',json.dumps(dict(training=list(TRAIN),fit=training,prior=sha(BASE),
                     masses=masses,witness=certs,observations={n:sha(WORK/'edge'/n/'ok.json') for n in names}),
                     indent=2)+'\n')
    for v in results:
        print(v['name'],v['rule'],v['triggered'],round(v['delta_q15']/32768,4),flush=True)
        if wire and v['rule']=='last':
            name=v['name']
            edge=dict(rows=[x[2] for x in choices[name]],delta_q15=v['delta_q15'],
                      identity=dict(occurrences=sha(WORK/'edge'/name/'ok.json'),model=sha(info)))
            mirror(name,BASE,AREA/'mirror/DecoderApp',WORK/'wire',edge)
            w,_=verify(WORK/'wire'/name)
            ref,_=verify(AREA/'wire'/name)
            print(name,'wire vs R85',w['delta']['total']-ref['delta']['total'],flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['freeze','check','wire'])
    p.add_argument('--out',type=Path)
    p.add_argument('names',nargs='*')
    a=p.parse_args()
    if a.mode=='freeze':
        study(TRAIN,WORK/'model',True)
    else:
        if not a.names or len(set(a.names))!=len(a.names):
            p.error('unique names required')
        study(a.names,a.out,wire=a.mode=='wire')
