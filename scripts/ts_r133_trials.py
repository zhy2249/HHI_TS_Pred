#!/usr/bin/env python3
"""Match non-skip opportunities and far support before pricing near silent trials on signed R131 rows."""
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
from ts_r85_fit import PRICE
from ts_r85_point import verify
from ts_r99_prefix import fit,records
from ts_r112_bracket import SOURCE,WORK as R112,EDGE
from ts_r115_remainder import TRAIN
from ts_r122_shift import predict
from ts_r129_silence import stage
from ts_r131_observe import WORK as R131
from ts_target_scope import role

WORK=ROOT/'runs/ts_r133'
ARMS=('pool','trials','matched')
BORDERS=('along','swapped','mean')


def classify(l,t,k):
    if not 0<=k<=2 or not -1<=l<=3 or not -1<=t<=3:raise ValueError('edge mask')
    valid=[x for x in (l,t) if x>=0]
    n=sum(x%2 for x in valid)
    f=sum(x//2 for x in valid)
    m=len(valid)-k
    if k>n:return 0,(0,0,0)
    return n-k,(1,m,(1+9*m+3*k+f) if m else 0)


def features(l,t,k,arms):
    e,labels=classify(l,t,k)
    if arms==ARMS:return (e,e,e),labels
    if arms!=BORDERS:raise ValueError('wrong contrast')
    valid=[v for v in (l,t) if v>=0]
    near=[v%2 for v in valid];far=[v//2 for v in valid]
    a=sum(x==y for x,y in zip(near,far,strict=True))
    b=sum(x==y for x,y in zip(near,reversed(far),strict=True))
    if (a+b)%2:raise ValueError('non-integral mean')
    return (a,b,(a+b)//2),(labels[2],)*3


def read(name):
    mode,seq,_,frames,_=name.split('_')
    if mode!='RA' or frames not in ('n33','n65') or role(mode,seq) not in ('primary','supplementary'):
        raise ValueError('local panel')
    shadow,src=verify(R112/'trace'/name)
    base,prev=verify(SOURCE/'v82'/name)
    signed,path=verify(R131/'fixed/v131'/name)
    if (shadow['inputs']['r82']!=sha(prev.parent/'ok.json') or base['inputs']['version']!=82 or
        signed['inputs']['version']!=131 or signed['frames']!=int(frames[1:]) or
        any(signed['inputs'][k]!=base['inputs'][k] for k in ('source','reference_receipt'))):
        raise ValueError('not the same anchor')
    edge=EDGE.iter_unpack(gzip.decompress((src/'HHI_R86_EDGE.gz').read_bytes()))
    trace=records(gzip.decompress((path/'footprint.gz').read_bytes()).decode())
    with (path/'pictures.csv').open() as f:order=[int(t['poc']) for t in csv.DictReader(f)]
    expected={order[i]:(n,v) for i,arm,k,n,_,v,*_ in (list(map(int,line.split()[1:]))
             for line in (path/'account.log').read_text().splitlines() if line.startswith('R78_P ')) if arm==28 and k==5}
    totals=Counter();cost=Counter();out=[]
    for row,side in zip(trace,edge,strict=True):
        poc,tid,ctx,x,y,w,h,d,left,right,g,_,_,_,_,before,bit,j,fee=row
        a,b,c,u,v,i,k,_,value,l,t,ls,ts=side
        if ((poc,x,y,w,h,ctx,bit)!=(a,b,c,u,v,i,value) or i!=25+k or
            (l<0)!=(not x) or (t<0)!=(not y) or not 0<=ls<=h or not 0<=ts<=w or
            not 0<=j<512 or bit not in (0,1) or PRICE[j][bit]-PRICE[before][bit]!=fee):
            raise ValueError('unpaired skip position')
        totals[poc]+=1;cost[poc]+=PRICE[j][bit]
        out.append((poc,l,t,k,j,bit))
    if {p:(totals[p],cost[p]) for p in totals}!=expected:raise ValueError('R131 ledger')
    return out,dict(current=signed['inputs']['reference_receipt'],v82=sha(prev.parent/'ok.json'),
                    edge=sha(src.parent/'ok.json'),v131=sha(path.parent/'ok.json'))


def train(data,arms=ARMS):
    cells=[[Counter() for _ in range(28)] for _ in arms]
    for name in TRAIN:
        for _,l,t,k,j,y in data[name][0]:
            inputs,labels=features(l,t,k,arms)
            p=2*j+1;v=p*(1024-p);r=1024*y-p
            for e,bank,g in zip(inputs,cells,labels,strict=True):
                x=64*e
                if g:bank[g].update(w=v,h=x*v,xx=x*x*v,r=r,t=x*r)
    model=[]
    for bank in cells:
        for a in bank:
            a['u']=a['w']*a['t']-a['h']*a['r']
            a['v']=a['w']*a['xx']-a['h']**2
            a['c']=(a['h']+a['w']//2)//a['w'] if a['w'] else 0
        u,v,k=fit(bank)
        if abs(k)>2**24:raise ValueError('slope bounds')
        model.append((u,v,k))
    return cells,model


def response(bank,k,g,e,j):
    return predict(j,k,64*e-bank[g]['c']) if bank[g]['v'] else j


def measure(name,data,cells,model,f,arms=ARMS):
    print(3,int(name in TRAIN),file=f)
    totals=Counter();detail=defaultdict(Counter)
    for poc,l,t,k,j,y in data:
        e,labels=classify(l,t,k)
        inputs,groups=features(l,t,k,arms)
        rows=[response(bank,param[2],g,z,j) for z,g,bank,param in zip(inputs,groups,cells,model,strict=True)]
        print(4,l,t,k,j,y,*rows,file=f)
        info=dict(events=1,ones=y,predicted=2*j+1,base=PRICE[j][y],
                  invalid=int(not labels[0]),eligible=int(bool(labels[1])))
        for key,q in zip(arms,rows,strict=True):
            d=PRICE[q][y]-PRICE[j][y]
            info.update({key:d,key+'_moves':int(j!=q),key+'_good':int(d<0),key+'_bad':int(d>0)})
        if arms==BORDERS:info['oriented']=int(inputs[0]!=inputs[1] and labels[2]>0)
        totals.update(info);detail[stage(poc),labels[2],e].update(info)
    return dict(name=name,fit=int(name in TRAIN),**totals),[dict(name=name,role=role_,cell=g,silent=e,**z)
                                            for (role_,g,e),z in sorted(detail.items())]


def audit(names,out,arms=ARMS):
    if len(names)!=len(set(names)) or not set(TRAIN)<=set(names):raise ValueError('missing training or duplicate')
    data={n:read(n) for n in names}
    cells,params=train(data,arms)
    points=[];details=[]
    WORK.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/'states'
        with path.open('x') as f:
            for x,y in PRICE:print(0,x,y,file=f)
            for bank in cells:
                for a in bank:print(1,*(a[k] for k in ('w','h','xx','r','t')),file=f)
            for p in params:print(2,*p,file=f)
            for name in names:
                r,extra=measure(name,data[name][0],cells,params,f,arms)
                points.append(r);details+=extra
        extra=['borders'] if arms==BORDERS else []
        checked=subprocess.check_output(['lake','env','lean','--run','CheckSilentTrials.lean',str(path),*extra],
                                        cwd=ROOT/'lean',text=True).strip()
        expect=' '.join(f'{k}={sum(r[k] for r in points)}' for k in ('events',*arms))
        if checked!=expect:raise ValueError(checked)
        proof=sha(path)
    report=dict(arms=arms,training=TRAIN,params=params,cells=cells,checked=checked,proof=proof,
                checker=sha(ROOT/'lean/CheckSilentTrials.lean'),lean=sha(ROOT/'lean/TSPred/SilentTrials.lean'),
                receipts={k:z[1] for k,z in data.items()},
                scope='Fixed R131 skip rows, actual syntax, Q15 local price differences only. No bytes inferred.')
    if arms==BORDERS:report['border']=sha(ROOT/'lean/TSPred/BorderMatch.lean')
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',points);write_csv(out/'cells.csv',details)
    publish_text(out/'identity.json',json.dumps(report,indent=2)+'\n')
    print(checked,[k for _,_,k in params])
    for r in points:print(r['name'],*(round(r[k]/32768,3) for k in arms))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names',nargs='+')
    parser.add_argument('--borders',action='store_true')
    parser.add_argument('--out',type=Path,required=True)
    arg=parser.parse_args()
    audit(arg.names,arg.out.resolve(),BORDERS if arg.borders else ARMS)
