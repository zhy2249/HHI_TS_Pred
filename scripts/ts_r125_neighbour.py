#!/usr/bin/env python3
"""Condition the R123 support row on left/top strength given the active count. All table arithmetic uses exact integers."""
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
from ts_r85_fit import PRICE
from ts_r85_point import load,verify
from ts_r87_pool import project
from ts_r99_prefix import records
from ts_r115_remainder import TRAIN
from ts_r118_selection import sample
from ts_r123_observe import WORK as R123
from ts_r125_build import WORK
from ts_observer_sources import original_inputs

ARMS=('shared','split','joint')
SLOTS=((0,0),(1,0),(1,1),(2,0),(2,1),(2,2))


def shape(c,x,picture):
    limit=(picture+1)//2 if c else picture
    step=2 if c else 4
    return (min(x,limit)+step-1)//step


def histogram(data,_):
    out=defaultdict(lambda:[0,0])
    for e in records(data):
        poc,c,seen,g,x,y,w,h,pw,ph,sx,sy,ex,ey,l,t,k,b,i,old,j,z,q,d=e
        active=(lambda v:v%4>0) if c==0 else (lambda v:(v//4)%16>0)
        strong=(lambda v:v%4>=2) if c==0 else (lambda v:(v//4)%4>=2 or (v//16)%4>=2)
        rect=shape(c,x,pw),shape(c,y,ph),shape(c,x+w,pw),shape(c,y+h,ph)
        interior=sx>0 and sy>0 and ex>sx and ey>sy
        if not (poc in range(65) and c in range(3) and g in range(14) and seen in range(2) and
                rect==(sx,sy,ex,ey) and 0<w<=32 and 0<h<=32 and 0<=l<256 and 0<=t<256 and
                (old==5-2*k if interior else l==t==0) and 0<=b<=k<=2 and
                k==active(l)+active(t) and b==strong(l)+strong(t) and i in range(6) and
                SLOTS[i]==(k,b) and z in range(2) and j in range(512) and q in range(512) and
                (k or j==q) and d==PRICE[q][z]-PRICE[j][z]):
            raise ValueError(f'wrong neighbourhood {e}')
        out[g,i+1,j][z]+=1
    if not out:raise ValueError('no R123 events')
    return out


def counts(cases):
    # One event per stratum with the mass of fair coins. k=0 is bypassed.
    values=[[[v,v] for v in (512,512,512,256,512,256)] for _ in range(14)]
    for name in TRAIN:
        for (g,addr,j),(a,b) in cases[name][2].items():
            if addr>1:
                s=values[g][addr-1]
                s[0]+=a*(2*j+1)
                s[1]+=b*(1023-2*j)
    return values


def distribution(group,z,k,h,arm):
    x=[s[z] for s in group]
    if arm=='joint':
        return x[1+h if k==1 else 3+h],sum(x[1:3] if k==1 else x[3:])
    a,b=x[2],x[1]
    c,d=x[4]+2*x[5],x[4]+2*x[3]
    if arm=='shared':a,b=a+c,b+d
    elif arm!='split':raise ValueError(arm)
    elif k==2:a,b=c,d
    return (2 if k==2 and h==1 else 1)*a**h*b**(k-h),(a+b)**k


def mass(group,k,h,arm):
    if not k or arm=='raw':return 1,1
    pos,ty=distribution(group,1,k,h,arm)
    neg,tn=distribution(group,0,k,h,arm)
    return pos*tn,neg*ty


def table(values,arm):
    return [[[project(mass(group,k,h,arm),j) for j in range(512)] for k,h in SLOTS] for group in values]


def select(rows,arm,g,i,j):
    return rows[g][i][j]


def evaluate(name,work,arm,rows):
    tab=''.join(' '.join(map(str,band))+'\n' for group in rows for band in group)
    point,txt,h=sample(name,work,arm,rows,version=123,label='R125 ',parse=histogram,
                      serialized=tab,project_row=select)
    if arm=='raw':
        _,base=verify(R123/'fixed/v123'/name)
        signed=records(gzip.decompress((base/'events.gz').read_bytes()).decode())
        for a,r in zip(signed,records(txt),strict=True):
            if a[:4]+a[13:15]+a[8:10]!=r[:4]+r[6:8]+r[20:22] or r[-1] or r[20]!=r[22]:
                raise ValueError('different base state')
    return point,txt,h


def audit(names,work,out):
    original_inputs(load(work/'mirror/build.json'),'c072dd7',
        ['source/Lib/CommonLib/TsTemporal.h','source/Lib/CommonLib/TsExposure.h','source/Lib/DecoderLib/CABACReader.cpp'])
    keys=list(dict.fromkeys([*TRAIN,*names]))
    identity=table([None]*14,'raw')
    raw={n:evaluate(n,work,'raw',identity) for n in keys}
    values=counts(raw)
    model={a:table(values,a) for a in ARMS}
    results=[];cells=[];metrics=[]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        proof=Path(tmp)/'cert'
        with proof.open('x') as fp:
            for a,b in PRICE:print(0,a,b,file=fp)
            for g,group in enumerate(values):
                for i,(a,b) in enumerate(group):print(1,g,i,a,b,file=fp)
                for z in (0,1):
                    a,b,c=(p[z] for p in group[3:]);d=a+b+c
                    one=group[1][z]+group[2][z]
                    metrics.append(dict(group=g,bit=z,first=group[2][z]/one,second=(b+2*c)/(2*d),
                                        dependence=4*a*c-b*b,covariance=(4*a*c-b*b)/(4*d*d)))
            for g in range(14):
                for i,(k,b) in enumerate(SLOTS):
                    for j in range(512):
                        print(2,g,k,b,j,*(model[a][g][i][j] for a in ARMS),file=fp)
            for name in keys:
                point,txt,h=raw[name];results.append(point)
                alternatives=[]
                for arm in ARMS:
                    pt,other,h2=evaluate(name,work,arm,model[arm])
                    if h!=h2:raise ValueError('trajectory mismatch')
                    alternatives.append(records(other));results.append(pt)
                series=defaultdict(Counter)
                print(3,int(name in TRAIN),file=fp)
                for event in zip(records(txt),*alternatives,strict=True):
                    r=event[0]
                    if any(v[:-2]!=r[:-2] for v in event[1:]):raise ValueError('different neighbours')
                    print(4,*r[:-2],*(v[-2] for v in event[1:]),file=fp)
                    g,i,j,z=r[3],r[18],r[20],r[21]
                    unit=series[g,i]
                    unit.update(n=1,hits=z,expected=2*j+1,fee=PRICE[j][z],mass1=z*(1023-2*j),mass0=(1-z)*(2*j+1))
                    unit.update({a:v[-1] for a,v in zip(ARMS,event[1:],strict=True)})
                cells.extend(dict(name=name,g=g,k=SLOTS[i][0],h=SLOTS[i][1],**s) for (g,i),s in sorted(series.items()))
        check=subprocess.check_output(['lake','env','lean','--run','CheckStrongNeighbour.lean',str(proof)],
                                       cwd=ROOT/'lean',text=True).strip()
        n=sum(x['n'] for x in cells)
        active=sum(x['n'] for x in cells if x['k'])
        fees=[sum(r['delta_q15'] for r in results if r['arm']==a) for a in ARMS]
        if check!=f'events={n} active={active} charges='+' '.join(map(str,fees)):raise ValueError(check)
        digest=sha(proof)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',results);write_csv(out/'groups.csv',cells);write_csv(out/'moments.csv',metrics)
    meta=dict(training=TRAIN,values=values,checked=check,proof=digest,checker=sha(ROOT/'lean/CheckStrongNeighbour.lean'),
              binary=sha(work/'mirror/DecoderApp'),scope='Fixed R123 reconstruction and SPS. Explicit CBF on the TS-eligible support path only.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(check)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.work.resolve(),a.out.resolve())
