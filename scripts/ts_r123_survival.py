#!/usr/bin/env python3
"""Envelope-free cross-channel TS support. Estimate two nonnegative slopes and retain both single-feature controls."""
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
from ts_r99_prefix import M,records
from ts_r115_remainder import TRAIN
from ts_r118_selection import sample
from ts_r122_observe import WORK as R122
from ts_r122_shift import predict
from ts_r123_build import WORK
from ts_observer_sources import original_inputs

ARMS=('present','strong','joint')


def features(e):
    poc,c,prior,x,y,w,h,pw,ph,sx,sy,ex,ey,n,a,b,mass,m1,m2=e[:19]
    grid=e[19:-4]
    j,bit,q,delta=e[-4:]
    cell=lambda p,limit:(min(p,(limit+1)//2)+1)//2
    if not (1<=c<=2 and 0<=prior<=c-1 and (sx,sy,ex,ey)==(cell(x,pw),cell(y,ph),cell(x+w,pw),cell(y+h,ph))
            and 0<n<=256 and len(grid)==(ex-sx)*(ey-sy)==n and all(0<=p<256 for p in grid)
            and a==sum((p&3)!=0 for p in grid) and b==sum((p&3)>1 for p in grid)
            and 0<max(w,h)<=32 and w*h==1<<((w*h).bit_length()-1)
            and bit in (0,1) and j in range(512) and q in range(512) and delta==PRICE[q][bit]-PRICE[j][bit]):
        raise ValueError('spatial or price mismatch')
    p=2*j+1
    return (poc,c-1+prior,(w*h).bit_length()-1),(256*a+n//2)//n,(256*b+n//2)//n,p*(1024-p),1024*bit-p


def histogram(data,_):
    h=defaultdict(lambda:[0,0])
    for e in records(data):
        (_,g,k),*_=features(e)
        h[g,k,e[-4]][e[-3]]+=1
    return h


def fit(cases):
    moments=defaultdict(Counter)
    for name in TRAIN:
        for e in cases[name]:
            (poc,g,k),x,y,w,r=features(e)
            moments[name,poc,g,k].update(w=w,h=x*w,l=y*w,xx=x*x*w,xy=x*y*w,yy=y*y*w,r=r,t=x*r,z=y*r)
    stats=[Counter() for _ in range(3)]
    for (_,_,g,_),m in moments.items():
        w=m['w'];h=m['h'];l=m['l']
        stats[g].update(a=w*m['xx']-h*h,b=w*m['xy']-h*l,c=w*m['yy']-l*l,
                        u=w*m['t']-h*m['r'],v=w*m['z']-l*m['r'])
    return [solve(*(m[k] for k in 'abcuv')) for m in stats]


def solve(a,b,c,u,v):
    det=a*c-b*b
    if min(a,c,det)<0:raise ValueError('invalid Gram matrix')
    def scalar(t,w):
        if w==0 and t>0:raise ValueError('unbounded direction')
        return (2*M*t+w)//(2*w) if t>0 else 0
    candidates=[(1,0,0),(a,M*u,0),(c,0,M*v),(det,M*(c*u-b*v),M*(a*v-b*u))]
    for d,x,y in candidates:
        if d<=0 or min(x,y)<0:continue
        f=a*x+b*y-M*d*u;g=b*x+c*y-M*d*v
        if min(f,g)<0 or f*x!=0 or g*y!=0:continue
        s,t=scalar(u,a),scalar(v,c)
        p,q=(2*x+d)//(2*d),(2*y+d)//(2*d)
        if max(s,t,p,q)>2**24:raise ValueError('slope range')
        return dict(matrix=[a,b,c,u,v],solution=[d,x,y],present=[s,0],strong=[0,t],joint=[p,q],raw=[0,0])
    raise ValueError('missing stationary point')


def counter(data,slopes):
    stats=Counter()
    bank=defaultdict(lambda:(0,0,0))
    for e in records(data):
        key,x,y,w,_=features(e)
        total,h,l=bank[key]
        if total>=2**49:total=h=l=0
        total+=w;h+=w*x;l+=w*y
        bank[key]=total,h,l
        u,v=slopes[key[1]]
        d=u*(x-(h+total//2)//total)+v*(y-(l+total//2)//total)
        j,b,q,cost=e[-4:]
        if e[16:19]!=bank[key] or q!=predict(j,d,1):raise ValueError('mismatched observation')
        stats.update(events=1,hits=b,changed=int(q!=j),base_q15=PRICE[j][b],delta_q15=cost,
                     good=int(cost<0),bad=int(cost>0))
    return stats


def measure(name,work,arm='raw',model=None):
    slopes=[[0,0]]*3 if arm=='raw' else [m[arm] for m in model]
    tab=''.join(f'{a} {b}\n' for a,b in slopes)
    point,data,_=sample(name,work,arm,model,version=122,label='R123 ',parse=histogram,
                         serialized=tab,counter=lambda text:counter(text,slopes))
    rows=list(records(data))
    if arm=='raw':
        _,base=verify(R122/'fixed/v122'/name)
        cbs=(r for r in records(gzip.decompress((base/'events.gz').read_bytes()).decode()) if r[3]>=11)
        for e,s in zip(rows,cbs,strict=True):
            if e[:3]+e[5:7]+e[-4:-2]!=s[:3]+s[-2:]+s[8:10]:
                raise ValueError('not the R122 support path')
    return point,rows


def main(names,work,out):
    original_inputs(load(work/'mirror/build.json'),'b3eee53',
        ['source/Lib/CommonLib/TsExposure.h','source/Lib/CommonLib/TsTemporal.h','source/Lib/DecoderLib/CABACReader.cpp'])
    keys=list(dict.fromkeys([*TRAIN,*names]))
    raw={n:measure(n,work) for n in keys}
    model=fit({n:raw[n][1] for n in TRAIN})
    print('parameters',[(m['present'][0],m['strong'][1],m['joint']) for m in model],flush=True)
    points=[];cells=[]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        witness=Path(tmp)/'events'
        with witness.open('x') as fp:
            for a,b in PRICE:print(0,a,b,file=fp)
            for m in model:print(1,*m['matrix'],*m['solution'],m['present'][0],m['strong'][1],*m['joint'],file=fp)
            for name in keys:
                p,ref=raw[name];points.append(p)
                alt=[]
                for arm in ARMS:
                    point,rows=measure(name,work,arm,model)
                    points.append(point);alt.append(rows)
                print(2,int(name in TRAIN),file=fp)
                buckets=defaultdict(Counter)
                for e,x,y,z in zip(ref,*alt,strict=True):
                    if not all(e[:-2]==u[:-2] for u in (x,y,z)):raise ValueError('different support states')
                    print(3,*e[:19],*e[-4:-2],x[-2],y[-2],z[-2],*e[19:-4],file=fp)
                    (_,g,k),*_=features(e)
                    buckets[g,k].update(n=1,sites=e[13],nonzero=e[14],larger=e[15],cbf=e[-3],
                        base=PRICE[e[-4]][e[-3]],present=x[-1],strong=y[-1],joint=z[-1])
                cells.extend(dict(name=name,group=g,logarea=k,**v) for (g,k),v in sorted(buckets.items()))
        status=subprocess.check_output(['lake','env','lean','--run','CheckLumaSurvival.lean',str(witness)],
                                        cwd=ROOT/'lean',text=True).strip()
        n=sum(c['n'] for c in cells);sites=sum(c['sites'] for c in cells)
        totals=[sum(r['delta_q15'] for r in points if r['arm']==a) for a in ARMS]
        if status!=f'events={n} sites={sites} charges='+' '.join(map(str,totals)):raise ValueError(status)
        proof=sha(witness)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',points);write_csv(out/'groups.csv',cells)
    meta=dict(training=TRAIN,models=model,checker=sha(ROOT/'lean/CheckLumaSurvival.lean'),checked=status,proof=proof,
         mirror=sha(work/'mirror/DecoderApp'),scope='R122 syntax trajectory. Chroma dual-tree residual support pricing only.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(status,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    main(a.names,a.work.resolve(),a.out.resolve())
