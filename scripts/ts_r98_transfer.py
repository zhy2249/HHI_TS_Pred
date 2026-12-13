#!/usr/bin/env python3
"""Eliminate common odds drift for the first ordinary raster site versus its two immediate axes."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import TRAIN, PRICE
from ts_r87_pool import fit
from ts_r93_exposure import collect
from ts_r97_origin import WORK as PREV,LABELS

WORK=ROOT/'runs/ts_r98'


def projected(u,v,j):
    lo,hi=0,512
    while hi-lo>1:
        mid=(lo+hi)//2
        if v*((1023-2*j)*mid)**3<=u*((2*j+1)*(512-mid))**3:
            lo=mid
        else:
            hi=mid
    return lo


def estimate(cases,training,f):
    original=fit([cases[n] for n in training],f,2)['masses']
    (a,b),(c,h)=original
    u=a*h;v=b*c
    mapped=[(projected(u*u,v*v,j),projected(v,u,j)) for j in range(512)]
    sums=[];expected=0;events=0
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        file=Path(folder)/'contrast'
        with file.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            print(1,a,b,c,h,file=fp)
            for j,(x,y) in enumerate(mapped):print(2,j,x,y,file=fp)
            for name,hist in cases.items():
                charges=[0,0];counts=[0,0]
                for (fam,k,j),(z,o) in sorted(hist.items()):
                    if fam!=f or not k:continue
                    q=mapped[j][k-1]
                    charges[k-1]+=z*(PRICE[q][0]-PRICE[j][0])+o*(PRICE[q][1]-PRICE[j][1])
                    counts[k-1]+=z+o
                    print(3,int(name in training),k,j,z,o,file=fp)
                sums.append(dict(name=name,family=LABELS[f],origin=counts[0],axes=counts[1],
                        origin_q15=charges[0],axes_q15=charges[1],delta_q15=sum(charges)))
                expected+=sum(charges);events+=sum(counts)
        status=subprocess.check_output(['lake','env','lean','--run','CheckGeometricContrast.lean',str(file)],
                                       cwd=ROOT/'lean',text=True).strip()
        if status!=f'events={events} delta_q15={expected}':
            raise ValueError('incorrect fitted counts or price')
        return sums,dict(training=training,family=LABELS[f],masses=original,check=status,sha256=sha(file))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    WORK.mkdir(exist_ok=True,parents=True)
    events={n:collect(n,PREV) for n in dict.fromkeys([*TRAIN,*a.names])}
    proof=[];rows=[];omit=[]
    for f in range(2):
        data,cert=estimate(events,TRAIN,f)
        proof.append(cert);rows.extend(data)
        for n,other in (TRAIN,TRAIN[::-1]):
            check,w=estimate({n:events[n],other:events[other]},[n],f)
            proof.append(w);omit.append(check[-1])
    for name in events:
        print(name,[round(x['delta_q15']/32768,3) for x in rows if x['name']==name])
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'prices.csv',rows)
    write_csv(a.out/'omit.csv',omit)
    publish_text(a.out/'identity.json',json.dumps(dict(checks=proof,
        cases={n:sha(PREV/'validated'/n/'ok.json') for n in events},
        checker=sha(ROOT/'lean/CheckGeometricContrast.lean'),scope='R92 symbols; fractional prices only'),indent=2)+'\n')


if __name__=='__main__':
    main()
