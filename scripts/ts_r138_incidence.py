#!/usr/bin/env python3
"""After R136, separate direction-specific incidence from conditional two-vote likelihood."""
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
from ts_r137_surplus import PRICE,SOURCE,TRAIN,read

WORK=ROOT/'runs/ts_r138'
ARMS=('level','shape','both')


def key(l,t,k):
    if not -1<=l<=3 or not -1<=t<=3 or not 0<=k<=2:raise ValueError('domain')
    if min(l,t)<0 or k>l%2+t%2:return -1,-1
    f=l//2+t//2
    if k==0 and f:return 0,f-1
    if k==2 and f<2:return 1,1-f
    return -1,-1


def fit(data):
    masses=[[[512,512] for _ in range(2)] for _ in range(2)]
    for name in TRAIN:
        for _,l,t,k,j,y,_ in data[name][0]:
            s,i=key(l,t,k)
            if s>=0:masses[s][i][int(y==s)]+=1023-2*j if y else 2*j+1
    return masses


def factors(bank,i):
    a,b=bank[i]
    x,y=(sum(v) for v in zip(*bank,strict=True))
    return (x,y),(a*y,b*x),(a,b)


def maprow(j,s,m):
    a,b=m if not s else reversed(m)
    if not (0<a<2**40 and 0<b<2**40 and 0<=j<512):raise ValueError('mass')
    u=a*(2*j+1)
    return 512*u//(u+b*(1023-2*j))


def audit(out):
    original=SOURCE/'r137_surplus/first/identity.json'
    sign=load(original)
    data={n:read(n) for n in sign['receipts']}
    if any(r[1]!=sign['receipts'][n] for n,r in data.items()):raise ValueError('new source')
    params=fit(data)
    rows=[];groups=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'states'
        with path.open('x') as f:
            for a,b in PRICE:print(0,a,b,file=f)
            for v in params:print(1,*v[0],*v[1],file=f)
            for name,(events,_) in data.items():
                print(2,int(name in TRAIN),file=f)
                total=Counter(n=len(events))
                by=defaultdict(Counter)
                for poc,l,t,k,j,y,_ in events:
                    s,i=key(l,t,k)
                    q=[j]*3
                    if s>=0:
                        q=[maprow(j,s,m) for m in factors(params[s],i)]
                        info=dict(selected=1,ones=y,expected=2*j+1,old=PRICE[j][y])
                        for arm,z in zip(ARMS,q,strict=True):
                            v=PRICE[z][y]-PRICE[j][y]
                            info[arm]=v
                            info[arm+'_good']=int(v<0)
                            info[arm+'_bad']=int(v>0)
                        total.update(info);by[s,i].update(info)
                    print(3,l,t,k,j,y,s,i,*q,file=f)
                rows.append(dict(name=name,fit=int(name in TRAIN),**total))
                for (s,i),z in sorted(by.items()):groups.append(dict(name=name,skip=2*s,votes=i+1,**z))
        checked=subprocess.check_output(['lake','env','lean','--run','CheckVoteIncidence.lean',str(path)],
                                         cwd=ROOT/'lean',text=True).strip()
        expected=' '.join(f'{k}={sum(t[k] for t in rows)}' for k in ('n','selected',*ARMS))
        if checked!=expected:raise ValueError(checked)
        proof=sha(path)
    out.mkdir(exist_ok=True,parents=True)
    meta=dict(training=TRAIN,params=params,checked=checked,proof=proof,checker=sha(ROOT/'lean/CheckVoteIncidence.lean'),
              lean=sha(ROOT/'lean/TSPred/VoteIncidence.lean'),control=sha(original),
              scope='Three fixed-decision prices within each of two disjoint native contexts. No physical rate inference.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    write_csv(out/'points.csv',rows);write_csv(out/'groups.csv',groups)
    print(checked,params)
    for s in [0,2]:
        for frame,group in [('n33','C'),('n33','B'),('n65','C')]:
            xs=[x for x in groups if x['skip']==s and frame in x['name'] and (group=='B')==('Cactus' in x['name'])]
            print(s,frame,group,sum(r['selected'] for r in xs),*(round(sum(r[a] for r in xs)/32768,3) for a in ARMS))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    audit(p.parse_args().out.resolve())
