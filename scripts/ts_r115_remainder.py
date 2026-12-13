#!/usr/bin/env python3
"""Test the part of the causal edge density that endpoint interpolation cannot represent. C-class fit only."""
import argparse
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE
from ts_r85_point import verify
from ts_r86_probe import EDGE
from ts_r99_prefix import fit
from ts_r104_overlap import project
from ts_r114_build import WORK as R114
from ts_r112_bracket import WORK as R112
from ts_target_scope import GROUPS,role

WORK=ROOT/'runs/ts_r115'
TRAIN=('RA_BQMall_s256_n33_q32','RA_BasketballDrill_s192_n33_q37')


def signal(n,mask,z):
    return 0 if mask<0 else (256*(2*z-n*((mask&1)+(mask>>1)))+n//2)//n


def read(name):
    tag,seq,offset,length,qp=name.split('_')
    if tag!='RA' or length not in ('n33','n65') or GROUPS[seq] not in 'BC':
        raise ValueError('only local RA primary C and supplemental B permitted')
    m,folder=verify(R114/'wire/budget'/name)
    shadow,source=verify(R112/'trace'/name)
    current,path=verify(R114/'fixed/v114'/name)
    if m['inputs']['origin']!=sha(source.parent/'ok.json') or current['inputs']['version']!=114:
        raise ValueError('mismatched prior source')
    raw=gzip.decompress((source/'HHI_R86_EDGE.gz').read_bytes())
    rows=gzip.decompress((folder/'states.gz').read_bytes()).decode().splitlines()
    with (path/'pictures.csv').open() as f:order=[int(r['poc']) for r in csv.DictReader(f)]
    expected={order[i]:(n,v) for i,arm,k,n,_,v,*_ in (list(map(int,t.split()[1:]))
            for t in (path/'account.log').read_text().splitlines() if t.startswith('R78_P ')) if arm==28 and k==5}
    totals=Counter();cost=Counter();events=[]
    for entry,record in zip(EDGE.iter_unpack(raw),rows,strict=True):
        poc,x,y,w,h,ctx,k,before,value,l,t,ls,ts=entry
        p,tid,r82,_,edge,full,_,_,j,target,*_=map(int,record.split()[1:])
        if (p,r82,target)!=(poc,before,value) or (l<0)!=(not x) or (t<0)!=(not y):
            raise ValueError('different skip token')
        s=signal(h,l,ls)+signal(w,t,ts)
        totals[p]+=1
        cost[p]+=PRICE[j][value]
        events.append((w,h,l,t,ls,ts,s,j,value))
    if {p:(totals[p],cost[p]) for p in totals}!=expected:
        raise ValueError('different R114 arithmetic prices')
    return events,dict(edge=sha(source.parent/'ok.json'),states=sha(folder.parent/'ok.json'),r114=sha(path.parent/'ok.json'))


def moments(data):
    u=v=0
    for *_,s,j,y in data:
        p=2*j+1
        u+=s*(1024*y-p)
        v+=s*s*p*(1024-p)
    return dict(u=u,v=v)


def audit(name,events,k,fp):
    seq=name.split('_')[1]
    usage='fit' if name in TRAIN else 'other_qp' if seq in {t.split('_')[1] for t in TRAIN} else 'other_sequence'
    if GROUPS[seq]=='B':usage='supplementary'
    print(2,int(name in TRAIN),file=fp)
    fees=Counter(events=0,nonzero=0,changed=0,wins=0,losses=0,delta_q15=0,base_q15=0)
    for r in events:
        *_,s,j,b=r
        q=project(j,s,k)
        d=PRICE[q][b]-PRICE[j][b]
        fees.update(events=1,nonzero=s!=0,changed=q!=j,wins=d<0,losses=d>0,delta_q15=d,base_q15=PRICE[j][b])
        print(3,*r,q,file=fp)
    return dict(name=name,group=GROUPS[seq],role=role('RA',seq),usage=usage,**moments(events),**fees)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    data={name:read(name) for name in dict.fromkeys([*TRAIN,*a.names])}
    weights=[moments(data[name][0]) for name in TRAIN]
    u,v,k=fit(weights)
    rows=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        witness=Path(tmp)/'proof'
        with witness.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            print(1,k,file=fp)
            for name,(events,_) in data.items():
                row=audit(name,events,k,fp)
                rows.append(row)
                print(name,row['changed'],round(row['delta_q15']/32768,4),flush=True)
        checked=subprocess.check_output(['lake','env','lean','--run','CheckEdgeRemainder.lean',str(witness)],
                                       cwd=ROOT/'lean',text=True).strip()
        n=sum(r['events'] for r in rows);d=sum(r['delta_q15'] for r in rows)
        if checked!=f'events={n} u={u} v={v} k={k} delta_q15={d}':raise ValueError(checked)
        proof=sha(witness)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'prices.csv',rows)
    publish_text(a.out/'identity.json',json.dumps(dict(training=TRAIN,k=k,separate=[fit([w])[-1] for w in weights],
              inputs={name:t[1] for name,t in data.items()},proof=proof,lean=checked,
              checker=sha(ROOT/'lean/CheckEdgeRemainder.lean'),scope='fixed R114 decision path, fractional price only'),indent=2)+'\n')
    print(checked)
