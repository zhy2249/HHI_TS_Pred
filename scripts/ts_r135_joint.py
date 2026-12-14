#!/usr/bin/env python3
"""Fit a joint integer tilt on R131 skip residuals with two separately centred border signals."""
import argparse
from collections import Counter,defaultdict
import csv
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE
from ts_r85_point import load
from ts_r99_prefix import M
from ts_r122_shift import predict
from ts_r129_silence import stage
from ts_r133_trials import TRAIN,BORDERS,read,classify,features

SOURCE=ROOT/'docs/experiments/results'
WORK=ROOT/'runs/ts_r135'
KEYS=('raw','trials','along','marginal_e','marginal_a','sum','joint')
CASES=[(l,t,k) for k in range(3) for l in range(-1,4) for t in range(-1,4)]


def signals(banks,l,t,k):
    e,labels=classify(l,t,k)
    a=features(l,t,k,BORDERS)[0][0]
    return tuple(64*value-info['c'] if info['v'] else 0 for value,info in
                 ((e,banks[0][labels[1]]),(a,banks[1][labels[2]])))


def nearest(x,d):
    if d<=0:raise ValueError('degenerate quadratic')
    return (2*x+d)//(2*d)


def solve(a,b,c,f,g):
    det=a*c-b*b
    u=nearest(c*f-b*g,det);w=nearest(a*g-b*f,det)
    if not (b>=0 and 2*abs(a*u+b*w-f)<=a-b and 2*abs(c*w+b*u-g)<=c-b):
        raise ValueError('missing lattice certificate')
    return nearest(f,a),nearest(g,c),u,w


def model(data):
    paths=[SOURCE/f'r{tag}/c9/identity.json' for tag in ('133_trials','134_borders')]
    models=[load(p) for p in paths]
    for m in models:
        if m['training']!=list(TRAIN) or any(data[n][1]!=m['receipts'][n] for n in TRAIN):
            raise ValueError('different controls')
    banks=models[0]['cells'][1],models[1]['cells'][0]
    i,j=models[0]['params'][1][2],models[1]['params'][0][2]
    a=b=c=f=g=0
    for name in TRAIN:
        for _,l,t,k,row,y in data[name][0]:
            x,z=signals(banks,l,t,k)
            p=2*row+1;v=p*(1024-p);r=1024*y-p
            a+=v*x*x;b+=v*x*z;c+=v*z*z;f+=M*r*x;g+=M*r*z
    h,s,u,w=solve(a,b,c,f,g)
    params=[(0,0),(i,0),(0,j),(h,0),(0,s),(h,s),(u,w)]
    if any(not 0<=v<=2**24 for pair in params for v in pair):raise ValueError('slope')
    tables={arm:[] for arm in KEYS}
    for l,t,k in CASES:
        x,z=signals(banks,l,t,k)
        for arm,(r,q) in zip(KEYS,params,strict=True):
            tables[arm].append(r*x+q*z)
    return banks,dict(sources=[sha(p) for p in paths],training=TRAIN,gram=[a,b,c,f,g],
                      coeffs=[i,j,h,s,u,w],keys=KEYS,params=params,tables=tables)


def index(l,t,k):
    if not (-1<=l<=3 and -1<=t<=3 and 0<=k<=2):raise ValueError('invalid mask')
    return 25*k+5*(l+1)+t+1


def header(f,banks,m):
    for x,y in PRICE:print(0,x,y,file=f)
    for bank in banks:
        for a in bank:print(1,*(a.get(k,0) for k in ('w','h','xx','r','t')),file=f)
    print(2,*m['gram'],*m['coeffs'],file=f)
    for n,key in enumerate(CASES):
        if index(*key)!=n:raise ValueError('cell')
        print(3,*key,*(m['tables'][arm][n] for arm in KEYS),file=f)


def measure(f,name,events,m):
    print(4,int(name in TRAIN),file=f)
    stats=Counter();parts=defaultdict(Counter)
    tables=list(m['tables'][arm] for arm in KEYS)
    for poc,l,t,k,j,y in events:
        idx=index(l,t,k)
        rows=[predict(j,tab[idx],1) for tab in tables]
        if rows[0]!=j:raise ValueError('identity')
        print(5,l,t,k,j,y,*rows,file=f)
        info=Counter(events=1,hits=y,base_q15=PRICE[j][y])
        for arm,q in zip(KEYS,rows,strict=True):
            d=PRICE[q][y]-PRICE[j][y]
            info.update({arm:d,arm+'_moves':int(j!=q),arm+'_good':int(d<0),arm+'_bad':int(d>0)})
        stats.update(info);parts[stage(poc)].update(info)
    return dict(name=name,fit=int(name in TRAIN),**stats),[dict(name=name,part=tag,**z) for tag,z in sorted(parts.items())]


def check(fpath,rows):
    test=subprocess.check_output(['lake','env','lean','--run','CheckJointBorder.lean',str(fpath)],
                                  cwd=ROOT/'lean',text=True).strip()
    n=sum(r['events'] for r in rows)
    if test!=f'n={n} charges='+' '.join(str(sum(r[a] for r in rows)) for a in KEYS):raise ValueError(test)
    return dict(checked=test,proof=sha(fpath),checker=sha(ROOT/'lean/CheckJointBorder.lean'),
                lean=sha(ROOT/'lean/TSPred/JointBorder.lean'))


def audit(names,out):
    if len(names)!=len(set(names)) or not set(TRAIN)<=set(names):raise ValueError('fit coverage')
    data={name:read(name) for name in names}
    banks,m=model(data)
    WORK.mkdir(parents=True,exist_ok=True)
    rows=[];parts=[]
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'states'
        with path.open('x') as f:
            header(f,banks,m)
            for name in names:
                r,extra=measure(f,name,data[name][0],m)
                rows.append(r);parts+=extra
        m.update(check(path,rows))
    for tag,arm in [('133_trials','trials'),('134_borders','along')]:
        with (SOURCE/f'r{tag}/c9/points.csv').open() as fp:
            expected={r['name']:int(r[arm]) for r in csv.DictReader(fp)}
        if any(r[arm]!=expected[r['name']] for r in rows):raise ValueError('changed prior cost')
    m.update(receipts={n:t[1] for n,t in data.items()},scope='R131 real rows, integer Q15 only. No syntax changes or inference of physical length.')
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',rows);write_csv(out/'parts.csv',parts)
    publish_text(out/'identity.json',json.dumps(m,indent=2)+'\n')
    print(m['checked'],m['coeffs'])
    for r in rows:print(r['name'],*(round(r[a]/32768,2) for a in KEYS[1:]))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names',nargs='+')
    parser.add_argument('--out',type=Path,required=True)
    arg=parser.parse_args()
    audit(arg.names,arg.out.resolve())
