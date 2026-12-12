#!/usr/bin/env python3
"""Integrate out the earlier support grid, freeze observation-only weights and compare actual paid R69 bin outcomes."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import json
from pathlib import Path
import subprocess

import numpy as np
from ts_grid_fit import native_table,TRAIN
from ts_r20_results import publish,write_csv
from ts_r20_window import ROOT,sha
from ts_r42_odds import D,INDEX


def load_cases(report,work):
    trial=json.loads((report/'identity.json').read_text());cases={}
    for rec in trial['observations']:
        name=rec['name'];d=work/name;m=json.loads((d/'ok.json').read_text())
        if sha(d/'ok.json')!=rec['receipt'] or sha(d/'hist.csv.gz')!=m['files']['hist.csv.gz']:raise ValueError('unregistered R82 state histogram')
        hist=Counter()
        with gzip.open(d/'hist.csv.gz','rt') as fp:
            for r in csv.DictReader(fp):
                if int(r['valid']):
                    hist[tuple(int(r[k]) for k in ('band','log2_area','row','drift','bit'))]+=int(r['count'])
        cases[name]=(m,hist)
    return cases,trial['collector']


def weights(counter,band):
    if not sum(counter.values()):return [0,0,0]
    # Jeffreys half-count for each feasible category; k1=0 forbids
    # an increase and k1=n forbids a decrease.
    return [2*counter[state]+1 if allowed else 0 for state,allowed in ((-1,band!=4),(0,True),(1,band!=0))]


def project(m,price,lo,hi):
    j=np.arange(512,dtype=np.int64);den=sum(m)
    if not den:return j,j
    one=m[0]*(2*lo+1)+m[1]*(2*j+1)+m[2]*(2*hi+1)
    near=np.minimum(511,one//(2*den))
    costs=(1024*den-one[:,None])*price[:,0]+one[:,None]*price[:,1]
    # Prefer the closest probability midpoint among equal integer prices.
    tie=np.abs(j[None,:]-near[:,None])
    choice=np.where(costs==costs.min(axis=1)[:,None],tie,1024).argmin(axis=1)
    return near,choice


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('freeze','evaluate'));p.add_argument('--report',required=True,type=Path)
    p.add_argument('--source',type=Path,default=ROOT/'runs/ts_r82/targets');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--model',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    cases,collector=load_cases(a.report,a.source);price=native_table();lo,hi=(INDEX[list(D).index(s)] for s in (-30,7))
    models={}
    if a.action=='freeze':
        if set(cases)!=set(TRAIN):raise ValueError('development sources differ')
        teacher=ROOT/'docs/experiments/results/r82_target/model/frozen.json'
        if [r[2] for r in json.loads(teacher.read_text())['winners'] if r[0]==2]!=[-30,7]:raise ValueError('teacher leaves differ')
        counts=defaultdict(Counter)
        for _,hist in cases.values():
            for (band,area,j,drift,bit),n in hist.items():
                if not 0<=band<=4 or not 0<=area<=10:raise ValueError('unexpected physical coverage')
                counts[band,-1][drift]+=n;counts[band,area][drift]+=n
        for band in range(5):
            for area in [-1,*range(11)]:
                counter=counts[band,area] or counts[band,-1]
                models[band,area]=weights(counter,band)
        cert=[' '.join(map(str,(0,j,int(x),int(y)))) for j,(x,y) in enumerate(price)]
        for key in sorted({tuple(m) for m in models.values()}):
            near,coarse=project(key,price,lo,hi)
            cert.append(' '.join(map(str,(1,*key,*np.column_stack((near,coarse)).ravel()))))
        path=w/'projection.txt';publish(path,'\n'.join(cert)+'\n')
        proof=subprocess.check_output(['lake','env','lean','--run','CheckHistoryProjection.lean',str(path)],cwd=ROOT/'lean',text=True).strip()
        a.model.parent.mkdir(parents=True,exist_ok=True)
        publish(a.model,json.dumps(dict(training=list(TRAIN),source=sha(a.report/'identity.json'),collector=collector,teacher=sha(teacher),
               counts='actual older/nearer occupancy ordering, no skip outcome in mixture estimation',classes=[
               dict(band=b,area=g,mass=m) for (b,g),m in models.items()],certificate=sha(path),lean=proof),indent=2)+'\n')
    frozen=json.loads(a.model.read_text())
    if collector!=frozen['collector'] or a.action=='evaluate' and set(cases)&set(frozen['training']):raise ValueError('invalid frozen comparison')
    models={(v['band'],v['area']):v['mass'] for v in frozen['classes']}
    tab={k:project(v,price,lo,hi) for k,v in models.items()}
    _,neutral=project((0,1,0),price,lo,hi)
    result=[]
    for name,(m,hist) in cases.items():
        cost=Counter();retained=Counter();codes=('teacher','neutral_price','band_near','band_price','area_near','area_price')
        for (band,area,j,drift,b),n in hist.items():
            alt=lo[j] if drift<0 else hi[j] if drift else j
            choices=(alt,neutral[j],tab[band,-1][0][j],tab[band,-1][1][j],tab[band,area][0][j],tab[band,area][1][j])
            for k,idx in zip(codes,choices):
                cost[k]+=n*(int(price[idx,b])-int(price[j,b]));retained[k]+=n*int(idx!=j)
        bits=m['native_bits'];result.append(dict(name=name,native_bits=bits,valid=sum(hist.values()),gates=m['gates'],
            **{k+'_delta_bits':cost[k]/32768 for k in codes},**{k+'_rate_pct':100*cost[k]/32768/bits for k in codes},
            projected_area_rows_changed=retained['area_near']))
    write_csv(out/'points.csv',result)
    publish(out/'identity.json',json.dumps(dict(model=sha(a.model),report=sha(a.report/'identity.json'),
        price_midpoint_self_minimizers=int(np.sum(((1024-(2*np.arange(512)+1)[:,None])*price[:,0]+(2*np.arange(512)+1)[:,None]*price[:,1]).min(axis=1)
        ==(1024-(2*np.arange(512)+1))*price[:,0]+(2*np.arange(512)+1)*price[:,1])),formal_full_points=0),indent=2)+'\n')


if __name__=='__main__':
    main()
