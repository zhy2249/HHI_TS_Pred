#!/usr/bin/env python3
"""Screen already-established support. Reproduce all R126 states, then remove the masked map on the same bins."""
import argparse
from collections import Counter,defaultdict
import gzip
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import verify
from ts_r99_prefix import records
from ts_r125_neighbour import evaluate
from ts_r126_freeze import PREV,MODE
from ts_r126_report import WORK as BASE,lookup,REG
from ts_target_scope import GROUPS,role

WORK=ROOT/'runs/ts_r128'
KEEP={0,2,3,10,11,12}


def signed(path):
    return records(gzip.decompress((path/'events.gz').read_bytes()).decode())


def audit(names,out):
    if len(names)!=len(set(names)):raise ValueError('duplicate input')
    points=[];conditions=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as area:
        witness=Path(area)/'mask'
        with witness.open('x') as fp:
            original=lookup(fp)
            modified=[[row if g in KEEP else list(range(512)) for row in group]
                      for g,group in enumerate(original)]
            for name in names:
                cls=role('RA',name.split('_')[1])
                if cls not in ('primary','supplementary'):raise ValueError(name)
                proof,_=verify(BASE/'fixed/v126'/name)
                before,path=verify(PREV/MODE/name)
                if before['inputs']['table']!=sha(BASE/'d14-rows.txt'):raise ValueError('changed R126')
                pt,stream,_=evaluate(name,PREV,'root_screen',modified)
                after,p=verify(PREV/'root_screen'/name)
                if before['inputs']['source']!=after['inputs']['source']:raise ValueError('different original')
                print(2,file=fp)
                groups=defaultdict(Counter)
                change=Counter(events=0,affected=0,better=0,worse=0,q15=0)
                for a,b in zip(signed(path),records(stream),strict=True):
                    poc,c,seen,g,x,y,w,h,pw,ph,sx,sy,ex,ey,l,t,k,high,index,old,j,bit,q,d=a
                    z,charge=b[-2:]
                    if a[:-2]!=b[:-2] or z!=(q if g in KEEP else j) or (g==10 and seen):
                        raise ValueError('unknown component order or different trajectory')
                    print(3,c,seen,g,w,h,l,t,index,j,bit,q,z,file=fp)
                    change.update(events=1,affected=int(z!=q),better=int(charge<d),worse=int(charge>d),q15=charge-d)
                    groups[g,k,high].update(n=1,hits=bit,expected=2*j+1,old=d,new=charge,weight0=(1-bit)*(2*j+1),
                                            weight1=bit*(1023-2*j))
                if change['q15']!=after['amount']-before['amount']:raise ValueError('fee mismatch')
                diff={k:after['fee'][k]-before['fee'][k] for k in ('renorm','flush','escape','total')}
                if diff['total']!=diff['renorm']+diff['flush']+diff['escape']:raise ValueError('packet size mismatch')
                conditions.extend(dict(name=name,g=g,k=k,h=h,**v) for (g,k,h),v in sorted(groups.items()))
                points.append(dict(name=name,group=GROUPS[name.split('_')[1]],role=cls,**change,**diff,
                     old_bitstream=proof['outputs']['stream.bin'],old_receipt=sha(path.parent/'ok.json'),new_receipt=pt['receipt']))
                print(name,change['affected'],round(change['q15']/32768,3),diff['total'],flush=True)
        status=subprocess.check_output(['lake','env','lean','--run','CheckRootSufficiency.lean',str(witness)],
                                       cwd=ROOT/'lean',text=True).strip()
        n,b,d=[sum(x[k] for x in points) for k in ('events','affected','q15')]
        if status!=f'events={n} affected={b} delta={d}':raise ValueError(status)
        digest=sha(witness)
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'points.csv',points);write_csv(out/'groups.csv',conditions)
    meta=dict(source=sha(REG/'table.json'),proof=digest,checked=status,checker=sha(ROOT/'lean/CheckRootSufficiency.lean'),
        scope='Against R126 on fixed R123 headers. Mask active if support is already established. I slices must use dual-tree ordering.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(status)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.out.resolve())
