#!/usr/bin/env python3
"""Score the ordered and two-source minimax neighbour tables on signed R123 states."""
import argparse
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
import gzip
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE
from ts_r85_point import load,verify
from ts_r87_pool import project
from ts_r99_prefix import records
from ts_r115_remainder import TRAIN
from ts_r122_report import RESULTS
from ts_r125_neighbour import WORK as PREV,SLOTS,counts,histogram,mass

WORK=ROOT/'runs/ts_r126'
ARMS=('shared','ordered','fee','envelope','positive_envelope')


def read(names):
    raw={}
    for n in dict.fromkeys([*TRAIN,*names]):
        signed,p=verify(PREV/'raw'/n)
        if signed['inputs']['source']!=sha(ROOT/'runs/ts_r123/fixed/v123'/n/'ok.json'):
            raise ValueError('wrong base stream')
        txt=gzip.decompress((p/'events.gz').read_bytes()).decode()
        raw[n]=sha(p.parent/'ok.json'),txt,histogram(txt,None)
    return raw


def separate(data,name):
    return counts({n:data[n] if n==name else (None,None,{}) for n in TRAIN})


def positive(t):
    a,b=mass(t,1,1,'shared')
    return a>b


@lru_cache(None)
def opt(p,q,j):
    if p==q:return j
    a=p*(2*j+1);b=q*(1023-2*j)
    choices=range(j,-1,-1) if p<q else range(j,512)
    return min(choices,key=lambda r:a*PRICE[r][1]+b*PRICE[r][0])


def endpoint(a,b):
    if a[0]<a[1] and b[0]<b[1]:return max((a,b),key=lambda m:Fraction(*m))
    if a[0]>a[1] and b[0]>b[1]:return min((a,b),key=lambda m:Fraction(*m))
    return 1,1


def derive(data):
    models=[counts(data),*[separate(data,n) for n in TRAIN]]
    ref=load(RESULTS/'r125_neighbour/c10/identity.json')
    if models[0]!=ref['values'] or list(TRAIN)!=ref['training']:raise ValueError('calibration')
    tables={a:[[[] for _ in range(6)] for _ in range(14)] for a in ARMS}
    for g in range(14):
        for i,(k,h) in enumerate(SLOTS):
            s,a,b=[mass(t[g],k,h,'shared') for t in models]
            soft=s if positive(models[0][g]) else (1,1)
            bound=endpoint(a,b)
            safe=bound if all(positive(t[g]) for t in models[1:]) else (1,1)
            for j in range(512):
                for arm,q in zip(ARMS,(project(s,j),project(soft,j),opt(*s,j),opt(*bound,j),opt(*safe,j)),strict=True):
                    tables[arm][g][i].append(q)
    return models,tables


def decompose(raw,tables):
    points=[];groups=[]
    for n,(receipt,txt,hist) in raw.items():
        stats=defaultdict(Counter)
        for e in records(txt):
            poc,c,prior,g,x,y,w,h,pw,ph,sx,sy,ex,ey,l,t,k,b,i,old,j,z,_,_=e
            if not k:continue
            p=2*j+1;res=1024*z-p
            for arm,table in tables.items():
                q=table[g][i][j]
                d0=PRICE[q][0]-PRICE[j][0];d1=PRICE[q][1]-PRICE[j][1]
                d=d1 if z else d0
                if 1024*d!=(1024-p)*d0+p*d1+res*(d1-d0):raise ValueError('price identity')
                stats[poc,g,k,arm].update(events=1,changed=int(q!=j),favorable=int(d<0),regressed=int(d>0),
                  delta=d,risk=(1024-p)*d0+p*d1,residual=res,contrast=d1-d0,product=res*(d1-d0))
        byarm=defaultdict(Counter);bygroup=defaultdict(Counter)
        for (poc,g,k,arm),t in stats.items():
            risk=Fraction(t['risk'],1024)
            drift=Fraction(t['residual']*t['contrast'],1024*t['events'])
            response=Fraction(t['product'],1024)-drift
            if risk+drift+response!=t['delta']:raise ValueError('non-closing charge')
            fees={key:t[key] for key in ('events','changed','favorable','regressed','delta')}
            fees.update(risk=risk,drift=drift,response=response)
            byarm[arm].update(fees)
            bygroup[g,k,arm].update(fees)
        def summarize(t):
            detail={k:t[k] for k in ('events','changed','favorable','regressed','delta')}
            detail.update({k+'_bits':float(t[k]/32768) for k in ('risk','drift','response')})
            return detail
        if byarm['shared']['delta']!=verify(PREV/'shared'/n)[0]['amount']:raise ValueError('R125 changed')
        points.extend(dict(name=n,training=int(n in TRAIN),arm=a,**summarize(byarm[a]),source=receipt) for a in ARMS)
        groups.extend(dict(name=n,arm=a,g=g,k=k,**summarize(s)) for (g,k,a),s in sorted(bygroup.items()))
        print(n,*[round(byarm[a]['delta']/32768,2) for a in ARMS],flush=True)
    return points,groups


def audit(names,out):
    raw=read(names)
    models,tables=derive(raw)
    points,groups=decompose(raw,tables)
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'states'
        with path.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            for m,t in enumerate(models):
                for g,values in enumerate(t):
                    for i,(x,y) in enumerate(values):print(1,m,g,i,x,y,file=fp)
            for g in range(14):
                for i,(k,h) in enumerate(SLOTS):
                    for j in range(512):
                        print(2,g,k,h,j,*(tables[a][g][i][j] for a in ARMS),file=fp)
            for name,(_,_,hist) in raw.items():
                print(3,TRAIN.index(name)+1 if name in TRAIN else 0,file=fp)
                for (g,i,j),(z,o) in sorted(hist.items()):
                    if i>1:print(4,g,i-1,j,z,o,file=fp)
        check=subprocess.check_output(['lake','env','lean','--run','CheckStrengthEnvelope.lean',str(path)],
                                       cwd=ROOT/'lean',text=True).strip()
        events=sum(x['events'] for x in points if x['arm']=='shared')
        amounts=[sum(x['delta'] for x in points if x['arm']==a) for a in ARMS]
        if check!=f'active={events} charges='+' '.join(map(str,amounts)):raise ValueError(check)
        digest=sha(path)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',points);write_csv(out/'groups.csv',groups)
    meta=dict(training=TRAIN,source=sha(RESULTS/'r125_neighbour/c10/identity.json'),checked=check,proof=digest,
         checker=sha(ROOT/'lean/CheckStrengthEnvelope.lean'),scope='Offline Q15 on actual R123 states. Level and interaction separated within POC, group and support count.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(check)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.out.resolve())
