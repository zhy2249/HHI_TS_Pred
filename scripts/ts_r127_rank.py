#!/usr/bin/env python3
"""Held-out transfer of sign-conditioned TS gt1 pricing, isolated by the R109 magnitude bound."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
import subprocess
import tempfile
from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE
from ts_r85_point import load
from ts_r87_pool import project
from ts_r99_prefix import records
from ts_r115_remainder import TRAIN
from ts_r118_selection import sample
from ts_r127_build import WORK

ARMS=('small','unresolved','large')


def direction(v):
    return (v>0)-(v<0)


def parse(text,_):
    data=defaultdict(lambda:[0,0])
    slots={};prev=-1
    for e in records(text):
        i,scan,x,y,lw,lh,a,b,l,t,value,r,s,neg,par,key,j,gt,q,fee=e
        if i==0:prev=-1;slots={}
        if not (len(slots)==i and prev<scan<16 and 0<=lw<=4 and 0<=lh<=4-lw and min(x,y)>=0):
            raise ValueError('order')
        w=1<<lw;dx=x%w;dy=y%(1<<lh);index=dx+w*dy
        z=0
        for coord,step,part,actual in ((dx,1,a,l),(dy,w,b,t)):
            if coord==0:
                if part!=actual:raise ValueError('external mismatch')
                prior=2*int(abs(part)>=2)
            else:
                old,v,prior=slots.get(index-step,(0,0,0))
                if (old,v)!=(actual,part):raise ValueError('unavailable neighbour')
            z=max(z,prior)
        p=max(abs(l),abs(t))
        sign=direction(a)+direction(b)
        label=0 if not sign else 1+2*s+int((sign<0)!=(value<0))
        if not (value and neg==int(value<0) and (x or not l) and (y or not t) and index not in slots and
                s==z and (s!=0 or p<=1) and (s!=2 or p>=2) and
                r==(1 if p==abs(value) else abs(value)+int(abs(value)<p)) and gt==(r>1) and
                par==(r%2 if gt else 0) and label==key and 0<=j<512 and 0<=q<512 and
                fee==PRICE[q][gt]-PRICE[j][gt]):raise ValueError('sign or rank')
        slots[index]=value,direction(value)*(1+gt+par),s if not gt else 2 if par or not s else 1
        data[0,key+1,j][gt]+=1
        prev=scan
    return data


def train(cases):
    # Columns are disagreement and agreement with nonzero neighbour signs.
    v=[[512,512] for _ in range(6)]
    for n in TRAIN:
        for (f,i,j),(a,b) in cases[n][2].items():
            if i<2:continue
            g=(i-2)//2;col=1-((i-2)%2)
            v[2*g][col]+=a*(2*j+1)
            v[2*g+1][col]+=b*(1023-2*j)
    return v


def target(model,arm,f,k,j):
    if not k or arm=='raw' or ARMS[(k-1)//2]!=arm:return j
    g=(k-1)//2
    neg,pos=model[2*g:2*g+2]
    column=k%2
    return project((pos[column]*sum(neg),neg[column]*sum(pos)),j)


def obtain(name,work,arm='raw',model=None):
    tab=''.join(' '.join(str(target(model,arm,0,k,j)) for j in range(512))+'\n' for k in range(7))
    return sample(name,work,arm,model,version=126,label='R127 ',parse=parse,project_row=target,serialized=tab)


def audit(names,work,out):
    for path,digest in load(work/'mirror/build.json').items():
        if sha(Path(path))!=digest:raise ValueError('changed build')
    cases=list(dict.fromkeys([*TRAIN,*names]))
    raw={n:obtain(n,work) for n in cases}
    m=train(raw)
    points=[];groups=[]
    with tempfile.TemporaryDirectory(dir=work) as t:
        proof=Path(t)/'witness'
        with proof.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            for x,y in m:print(1,x,y,file=fp)
            for name in cases:
                point,payload,hist=raw[name];points.append(point)
                streams=[]
                for arm in ARMS:
                    row,txt,h=obtain(name,work,arm,m)
                    if hist!=h:raise ValueError('different support')
                    points.append(row);streams.append(records(txt))
                print(2,int(name in TRAIN),file=fp)
                part=defaultdict(Counter)
                for e,*arms in zip(records(payload),*streams,strict=True):
                    if any(x[:-2]!=e[:-2] for x in arms):raise ValueError('unmatched position')
                    i,scan,x,y,lw,lh,a,b,l,t,value,r,s,neg,par,key,j,gt,_,_=e
                    q=arms[s][-2]
                    if any(v[-2]!=target(m,label,0,key,j) for v,label in zip(arms,ARMS,strict=True)):
                        raise ValueError('different row')
                    print(3,*e[:-2],q,file=fp)
                    p=max(abs(l),abs(t))
                    side=0 if key==0 else 1+(key-1)%2
                    part[s,side,min(p,4)].update(n=1,gt1=gt,base_p=2*j+1,actual_p=2*q+1,
                                     charge=PRICE[q][gt]-PRICE[j][gt],base=PRICE[j][gt],changed=int(q!=j))
                groups.extend(dict(name=name,state=s,orientation=o,predictor_cap4=p,**c)
                              for (s,o,p),c in sorted(part.items()))
        status=subprocess.check_output(['lake','env','lean','--run','CheckSignedRank.lean',str(proof)],
                                       cwd=ROOT/'lean',text=True).strip()
        n=sum(x['n'] for x in groups);oriented=sum(x['n'] for x in groups if x['orientation'])
        amounts=[sum(x['delta_q15'] for x in points if x['arm']==arm) for arm in ARMS]
        if status!=f'events={n} oriented={oriented} charges='+' '.join(map(str,amounts)):raise ValueError(status)
        digest=sha(proof)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'points.csv',points);write_csv(out/'groups.csv',groups)
    meta=dict(training=TRAIN,counts=m,checked=status,proof=digest,binary=sha(work/'mirror/DecoderApp'),
       checker=sha(ROOT/'lean/CheckSignedRank.lean'),scope='R126 original header, independent gt1 interventions. Non-BDPCM regular first pass only.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print(status)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(a.names,a.work.resolve(),a.out.resolve())
