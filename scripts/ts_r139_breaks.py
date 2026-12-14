#!/usr/bin/env python3
"""Condition the negative R86 correction on matched neutral cells. Keep the orientation-only control separate."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load
from ts_r137_surplus import PRICE,SOURCE,TRAIN,LIMIT,read

WORK=ROOT/'runs/ts_r139'
ARMS=('flat','power','restored','assigned')


def key(l,t,k):
    if not -1<=l<=3 or not -1<=t<=3 or not 0<=k<=2:raise ValueError('domain')
    f=l//2+t//2
    if min(l,t)<0 or k==0 or k>l%2+t%2 or f>k:return -1,-1,0
    shared=int(l==3)+int(t==3)
    return k-1,k-f,max(0,k-shared)


def fit(data):
    groups=[[[512,512] for _ in range(2)] for _ in range(2)]
    for name in TRAIN:
        for _,l,t,k,j,y,_ in data[name][0]:
            g,m,_=key(l,t,k)
            if g>=0 and m<2:
                groups[g][m][1-y]+=1023-2*j if y else 2*j+1
    a=sum(x[0]*n[1] for n,x in groups)
    b=sum(x[1]*n[0] for n,x in groups)
    if not 0<a<=b:raise ValueError('no negative matched association')
    return groups,(a,b)


def schedule(a,b):
    x,y=LIMIT
    return [(1,1),(a,b),(a*a,b*b),(a*a*y,b*b*x),(a*y,b*x)]


def codes(l,t,k):
    g,m,x=key(l,t,k)
    if g<0:return (0,0,0,0)
    return (int(m>0),m,3 if m==2 else m,4 if x>m else 3 if m==2 else m)


def projection(a,b,j):
    u=a*(2*j+1)
    return 512*u//(u+b*(1023-2*j))


def measure(name,events,tables,f):
    print(2,int(name in TRAIN),file=f)
    total=Counter(n=len(events));parts=defaultdict(Counter)
    for poc,l,t,k,j,y,_ in events:
        g,m,x=key(l,t,k)
        labels=codes(l,t,k)
        q=[tables[i][j] for i in labels]
        print(3,l,t,k,j,y,g,m,x,*q,file=f)
        if g<0:continue
        info=dict(eligible=1,forced=int(m>0),cross=int(x>m),hits=y,expected=2*j+1,base=PRICE[j][y])
        for arm,row in zip(ARMS,q,strict=True):
            d=PRICE[row][y]-PRICE[j][y]
            info[arm]=d;info[arm+'_good']=int(d<0);info[arm+'_bad']=int(d>0)
        total.update(info);parts[k,m,x].update(info)
    return dict(name=name,fit=int(name in TRAIN),**total),[dict(name=name,skip=k,minimum=m,assigned_min=x,**v)
                                               for (k,m,x),v in sorted(parts.items())]


def audit(out):
    earlier=SOURCE/'r137_surplus/first/identity.json'
    ref=load(earlier)
    data={name:read(name) for name in ref['receipts']}
    if any(r[1]!=ref['receipts'][k] for k,r in data.items()):raise ValueError('prior')
    groups,model=fit(data)
    weights=schedule(*model)
    tables=[[projection(a,b,j) for j in range(512)] for a,b in weights]
    rows=[];parts=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'states'
        with path.open('x') as fp:
            for a,b in PRICE:print(0,a,b,file=fp)
            print(1,*model,file=fp)
            for name,(events,_) in data.items():
                r,extra=measure(name,events,tables,fp)
                rows.append(r);parts+=extra
        test=subprocess.check_output(['lake','env','lean','--run','CheckForcedBreak.lean',str(path)],
                                     cwd=ROOT/'lean',text=True).strip()
        n,u,v=[sum(r[k] for r in rows) for k in ('n','forced','cross')]
        if test!=f'events={n} forced={u} cross={v} fees='+' '.join(str(sum(r[k] for r in rows)) for k in ARMS):
            raise ValueError('different prices')
        proof=sha(path)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',rows);write_csv(out/'groups.csv',parts)
    meta=dict(source=sha(earlier),fitted=groups,training=TRAIN,model=model,weights=weights,checked=test,proof=proof,
              lean=sha(ROOT/'lean/TSPred/ForcedBreak.lean'),checker=sha(ROOT/'lean/CheckForcedBreak.lean'),
              scope='Fixed R136 skip syntax, Q15 only. Powers use unbounded integer arithmetic offline.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(test,groups,model)
    for r in rows:print(r['name'],r['forced'],r['cross'],*(round(r[k]/32768,3) for k in ARMS))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    audit(p.parse_args().out.resolve())
