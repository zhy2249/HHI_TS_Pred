#!/usr/bin/env python3
"""Attribute the 65-frame drift to separate support and silent-mode costs, then price exposure conditioning on R126."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import json
import math
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_point import load,verify
from ts_r87_pool import fit,project
from ts_r113_bet import observations,PRICE
from ts_r115_remainder import TRAIN
from ts_r126_observe import WORK as BASE
from ts_target_scope import role

WORK=ROOT/'runs/ts_r129'
ARMS=('constant','separate','pooled')


def row_set(name):
    if role('RA',name.split('_')[1]) not in ('primary','supplementary'):raise ValueError('B/C local only')
    observed=ROOT/'runs/ts_r114/wire/budget'/name
    ref=ROOT/'runs/ts_r112/trace'/name
    if not (ref/'ok.json').exists() or not (observed/'ok.json').exists():raise ValueError('existing reference observations required')
    m,trace=verify(observed)
    source,folder=verify(BASE/'fixed/v126'/name)
    if m['inputs']['origin']!=sha(ref/'ok.json') or source['inputs']['version']!=126:raise ValueError('origin')
    with (folder/'pictures.csv').open() as f:order=[int(x['poc']) for x in csv.DictReader(f)]
    expected={}
    for line in (folder/'account.log').read_text().splitlines():
        if line.startswith('R78_P '):
            i,arm,f,n,_,fee,*_=map(int,line.split()[1:])
            if f==5:expected[order[i],arm]=(n,fee)
    rows=[];totals=defaultdict(Counter)
    replay=gzip.decompress((trace/'states.gz').read_bytes()).decode().splitlines()
    for old,record in zip(replay,observations(name,5*32768),strict=True):
        e,g,off,a,b,c,p,l,s,t=record
        fields=list(map(int,old.split()[1:]))
        if (fields[:7]!=[e.poc,e.tid,e.row,a,b,c,p] or fields[8:11]!=[l,e.bit,s] or fields[12]!=t or
            e.w*e.h>1024 or e.bit and e.target):raise ValueError('different R114 input')
        f=1 if g==0 else 2 if g==4 else 0
        k=(e.w*e.h).bit_length()-1
        rows.append((e,f,k,a,c,l))
        totals[e.poc].update(n=1,native=e.native,live=PRICE[l][e.bit])
    result={(p,arm):(r['n'],r[key]) for p,r in totals.items() for arm,key in ((0,'native'),(28,'live'))}
    if result!=expected:raise ValueError('not the R126 skip rows')
    return rows,dict(production=sha(folder.parent/'ok.json'),prior=sha(observed/'ok.json'),geometry=sha(ref/'ok.json'))


def models(sets):
    samples=defaultdict(lambda:[0,0])
    for n in TRAIN:
        for e,f,k,a,c,j in sets[n][0]:
            if f:
                for i in (0,f):samples[i,11-k,j][e.bit]+=1
    result=[fit([samples],i,11) for i in range(3)]
    for m in result:m['common']=[sum(row[k] for row in m['masses']) for k in (0,1)]
    return result


def adjust(model,arm,f,k,j):
    if f==0:return j
    if arm=='constant':pair=model[0]['common']
    else:pair=model[0 if arm=='pooled' else f]['pools'][10-k]
    return project(pair,j)


def stage(poc):
    return 'endpoint' if poc==32 else 'prefix' if poc<32 else 'second'


def audit(names,out):
    data={n:row_set(n) for n in dict.fromkeys([*TRAIN,*names])}
    model=models(data)
    details=[];points=[];roles=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'states'
        with path.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            for m in model:
                d=math.lcm(*(a+b for a,b in m['pools']))
                print(1,d,*m['common'],file=fp)
                for (a,b),(u,v) in zip(m['masses'],m['pools'],strict=True):
                    print(2,a,b,d*u//(u+v),u,v,file=fp)
            for name,(rows,proof) in data.items():
                print(3,int(name in TRAIN),file=fp)
                groups=defaultdict(Counter);stats=defaultdict(Counter);total=Counter()
                for e,f,k,r85,r86,j in rows:
                    z,o=PRICE[e.row];a,b=PRICE[r85]
                    debit=(a-z)-(b-o)
                    q=[adjust(model,arm,f,k,j) for arm in ARMS]
                    print(4,e.w,e.h,e.dl,e.dr,e.left,e.right,e.target,e.bit,e.row,r85,j,f,*q,file=fp)
                    values=dict(n=1,silent=int(f>0),miss=1-e.bit,nonzero=int(e.target>0),
                       no_residual=int(not e.bit and not e.target),expected_miss=1023-2*r85,
                       final_miss=1023-2*j,before_miss=1023-2*e.row,if_skip=b-o,exception=debit*(1-e.bit),
                       support_part=debit*int(e.target>0),silent_part=debit*int(not e.bit and not e.target),
                       r82=e.cost-e.native,bracket=PRICE[r85][e.bit]-e.cost,edge=PRICE[r86][e.bit]-PRICE[r85][e.bit],
                       hedge=PRICE[j][e.bit]-PRICE[r86][e.bit],live=PRICE[j][e.bit]-e.native)
                    if values['bracket']!=values['if_skip']+values['exception']:raise ValueError('inconsistent price')
                    values.update({arm:PRICE[v][e.bit]-PRICE[j][e.bit] for arm,v in zip(ARMS,q,strict=True)})
                    total.update(values)
                    groups[stage(e.poc),f,k].update(values)
                    for family in (-1,int(f>0)):stats[stage(e.poc),family].update(values)
                points.append(dict(name=name,fit=int(name in TRAIN),**total))
                details.extend(dict(name=name,part=p,family=f,log_area=k,**z) for (p,f,k),z in sorted(groups.items()))
                roles.extend(dict(name=name,part=p,silent_group=f,**z) for (p,f),z in sorted(stats.items()))
                print(name,total['silent'],*[round(total[a]/32768,2) for a in ARMS],flush=True)
        checked=subprocess.check_output(['lake','env','lean','--run','CheckSilentExposure.lean',str(path)],
                                     cwd=ROOT/'lean',text=True).strip()
        n,s,d=[sum(p[k] for p in points) for k in ('n','silent','bracket')]
        fees=[sum(p[k] for p in points) for k in ARMS]
        if checked!=f'events={n} silent={s} bracket={d} charges='+' '.join(map(str,fees)):raise ValueError(checked)
        digest=sha(path)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',points);write_csv(out/'classes.csv',details);write_csv(out/'roles.csv',roles)
    meta=dict(checked=checked,proof=digest,checker=sha(ROOT/'lean/CheckSilentExposure.lean'),models=model,training=TRAIN,
        receipts={n:v[1] for n,v in data.items()},scope='Per-profile Q15. 33/65 retain separate results, no combined mean. R126 after R114 adaptive mix, unchanged skip syntax.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(checked)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.out.resolve())
