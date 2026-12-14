#!/usr/bin/env python3
"""Change only the rational tilt, reusing the frozen R135 joint and univariate estimates."""
import argparse
import csv
import json
import math
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load
from ts_r135_joint import SOURCE,TRAIN,PRICE,index,predict,read
from ts_r135_wire import frozen,FROZEN

KEYS=('sum','joint')
U=2**22
WORK=ROOT/'runs/ts_r136'


def odds(j,d):
    if not -U<=d<=U or not 0<=j<512:raise ValueError('symmetric range')
    return (2*U+d)*(2*j+1),(2*U-d)*(1023-2*j)


def project(j,d):
    a,b=odds(j,d)
    return 512*a//(a+b)


def equivalent(d):
    if abs(d)>U:raise ValueError('tilt outside checked domain')
    a=abs(d);den=2*U-a
    mag=(2*U*a+den//2)//den
    delta=-mag if d<0 else mag
    if any(project(j,d)!=predict(j,delta,1) for j in range(512)):
        raise ValueError('cannot reuse the mirror for this tilt')
    return delta


def header(fp,tables):
    for a,b in PRICE:print(0,a,b,file=fp)
    shift={};novel={}
    for i,key in enumerate(KEYS):
        shift[key]=[]
        for p,d in enumerate(tables[key]):
            if d not in novel:novel[d]=equivalent(d)
            print(1,75*i+p,d,novel[d],file=fp)
            shift[key].append(novel[d])
    return shift


def measure(f,name,events,m):
    out=dict(name=name,fit=int(name in TRAIN),events=len(events))
    vals={arm:[0,0,0,0,0.0,0.0] for arm in KEYS}
    for _,l,t,k,j,y in events:
        i=index(l,t,k)
        rows=[]
        for arm in KEYS:
            d=m['tables'][arm][i]
            old=predict(j,d,1);q=project(j,d)
            rows.append(q)
            a,b=odds(j,d)
            v=vals[arm]
            v[0]+=PRICE[old][y]-PRICE[j][y]
            v[1]+=PRICE[q][y]-PRICE[j][y]
            v[2]+=int(q!=old);v[3]+=int(q!=j)
            ref=2*j+1 if y else 1023-2*j
            v[4]+=math.log2(ref*(a+b)/(1024*(a if y else b)))
            v[5]+=math.log2(ref/(2*q+1 if y else 1023-2*q))
        print(2,l,t,k,j,y,*rows,file=f)
    for key,v in vals.items():
        old,new,changed,moved,rational,grid=v
        out.update({key:old,'symmetric_'+key:new,key+'_changes':changed,key+'_moves':moved,
                    key+'_rational':rational,key+'_grid':grid})
    return out


def verify(fpath,rows):
    checked=subprocess.check_output(['lake','env','lean','--run','CheckSymmetricTilt.lean',str(fpath)],
                                     cwd=ROOT/'lean',text=True).strip()
    n=sum(r['events'] for r in rows)
    def pair(label):return ','.join(str(sum(r[label+a] for r in rows)) for a in KEYS)
    if checked!=f"states=76800 events={n} old={pair('')} new={pair('symmetric_')}":raise ValueError(checked)
    return dict(checked=checked,proof=sha(fpath),checker=sha(ROOT/'lean/CheckSymmetricTilt.lean'),
                lean=sha(ROOT/'lean/TSPred/SymmetricTilt.lean'),base=sha(FROZEN/'identity.json'))


def audit(out):
    _,m=frozen()
    with (FROZEN/'points.csv').open() as f:old={t['name']:t for t in csv.DictReader(f)}
    source=load(FROZEN/'identity.json')
    rows=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'cases'
        with path.open('x') as f:
            shifts=header(f,m['tables'])
            for name in old:
                events,sig=read(name)
                r=measure(f,name,events,m)
                if sig!=source['receipts'][name] or any(r[key]!=int(old[name][key]) for key in KEYS):
                    raise ValueError('different R135')
                rows.append(r)
        result=verify(path,rows)
    result.update(equivalent=shifts,scope='Q15 only on R135 controls. The rounded substitute is accepted after all 512 rows agree.')
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',rows)
    publish_text(out/'identity.json',json.dumps(result,indent=2)+'\n')
    print(result['checked'])
    for r in rows:print(r['name'],*(round((r['symmetric_'+key]-r[key])/32768,3) for key in KEYS))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    audit(p.parse_args().out.resolve())
