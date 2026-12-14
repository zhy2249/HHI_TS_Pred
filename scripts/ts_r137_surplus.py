#!/usr/bin/env python3
"""Assess the missing second vote under the R86 saturation rule, conditional on the deployed R136 output."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_r86_boundary import adjust
from ts_r99_prefix import records
from ts_r135_joint import PRICE,TRAIN,SOURCE
from ts_r136_observe import WORK as R136
from ts_target_scope import GROUPS,role

WORK=ROOT/'runs/ts_r137'
LIMIT=(670308,473672)
ARMS=('raw','shared','split')


def signal(l,t,k):
    f=sum(x//2 for x in (l,t) if x>=0)
    if not -1<=l<=3 or not -1<=t<=3 or not 0<=k<=2:raise ValueError('domain')
    return int(f-k==2)-int(k-f==2)


def clamp(a,b):
    if min(a,b)<1:raise ValueError('empty')
    if a<b:return 1,1
    if a*LIMIT[1]>b*LIMIT[0]:return LIMIT
    return a,b


def read(name):
    if not name.startswith('RA_') or role('RA',name.split('_')[1]) not in ('primary','supplementary'):
        raise ValueError('scope')
    signed,base=verify(R136/'fixed/v136'/name)
    if signed['frames'] not in (33,65) or signed['inputs']['version']!=136:
        raise ValueError('source version')
    with (base/'pictures.csv').open() as f:order=[int(t['poc']) for t in csv.DictReader(f)]
    expected={order[i]:(n,v) for i,arm,k,n,_,v,*_ in (list(map(int,line.split()[1:]))
             for line in (base/'account.log').read_text().splitlines() if line.startswith('R78_P ')) if arm==28 and k==5}
    cost=Counter();pop=Counter();events=[]
    for r in records(gzip.decompress((base/'borders.gz').read_bytes()).decode()):
        poc,i,x,y,w,h,l,t,k,prior,b,j,delta=r
        if (i!=25+k or (l<0)!=(x==0) or (t<0)!=(y==0) or b not in (0,1) or
            not 0<=j<512 or PRICE[j][b]-PRICE[prior][b]!=delta):
            raise ValueError('unpaired data')
        pop[poc]+=1;cost[poc]+=PRICE[j][b]
        events.append((poc,l,t,k,j,b,signal(l,t,k)))
    if {p:(pop[p],cost[p]) for p in pop}!=expected:raise ValueError('changed R136 prices')
    return events,sha(base.parent/'ok.json')


def fit(data):
    masses=[[512,512] for _ in range(3)]
    for name in TRAIN:
        for _,l,t,k,j,b,d in data[name][0]:
            if not d:continue
            for i in (0,1 if d>0 else 2):
                masses[i][int((d>0)!=bool(b))]+=1023-2*j if b else 2*j+1
    return masses,[clamp(*m) for m in masses]


def audit(names,out):
    if len(set(names))!=len(names) or not set(TRAIN)<=set(names):raise ValueError('coverage')
    data={name:read(name) for name in names}
    raw,fitted=fit(data)
    stats=[];cells=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'states'
        with path.open('x') as f:
            for x,y in PRICE:print(0,x,y,file=f)
            for a,b in zip(raw,fitted,strict=True):print(1,*a,*b,file=f)
            for name,(events,receipt) in data.items():
                print(2,int(name in TRAIN),file=f)
                total=Counter();by=defaultdict(Counter)
                for poc,l,t,k,j,y,d in events:
                    rows=[adjust(p,j,d) for p in (LIMIT,fitted[0],fitted[1 if d>0 else 2])]
                    print(3,l,t,k,j,y,d,*rows,file=f)
                    info=dict(events=1,selected=int(d!=0),hits=y,expected=2*j+1,base=PRICE[j][y])
                    for arm,q in zip(ARMS,rows,strict=True):
                        fee=PRICE[q][y]-PRICE[j][y]
                        info.update({arm:fee,arm+'_wins':int(fee<0),arm+'_losses':int(fee>0)})
                    total.update(info)
                    if d:by[d].update(info)
                stats.append(dict(name=name,fit=int(name in TRAIN),group=GROUPS[name.split('_')[1]],**total))
                for d,z in by.items():cells.append(dict(name=name,direction=d,**z))
        checked=subprocess.check_output(['lake','env','lean','--run','CheckEdgeSurplus.lean',str(path)],
                                         cwd=ROOT/'lean',text=True).strip()
        expected=' '.join(f'{k}={sum(s[k] for s in stats)}' for k in ('events','selected',*ARMS)).replace('selected=','active=')
        if expected!=checked:raise ValueError(checked)
        proof=sha(path)
    meta=dict(checked=checked,proof=proof,checker=sha(ROOT/'lean/CheckEdgeSurplus.lean'),lean=sha(ROOT/'lean/TSPred/EdgeSurplus.lean'),
              training=TRAIN,source=sha(ROOT/'source/Lib/CommonLib/TsBracketOdds.h'),raw=raw,fitted=fitted,
              receipts={k:v[1] for k,v in data.items()},scope='Q15 on the unchanged R136 syntax only, reported by duration and class.')
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',stats);write_csv(out/'directions.csv',cells)
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(checked,raw,fitted)
    for r in stats:print(r['name'],r['selected'],*(round(r[k]/32768,3) for k in ARMS))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.out.resolve())
