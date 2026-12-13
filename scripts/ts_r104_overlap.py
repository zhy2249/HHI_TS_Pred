#!/usr/bin/env python3
"""Fit a robust projected overlap on the original training windows, and measure R103 intercept drift."""
import argparse
from collections import Counter,defaultdict
from fractions import Fraction
import gzip
import json
from pathlib import Path
import subprocess
import tempfile

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import PRICE,TRAIN
from ts_r85_point import verify
from ts_r99_prefix import fit,M,records
from ts_r103_model import WORK as R103

WORK=ROOT/'runs/ts_r104'


def raw(name):
    m,path=verify(R103/'traces'/name)
    if m['inputs']['model']!=sha(R103/'model.json'):raise ValueError('changed previous model')
    return list(records(gzip.decompress((path/'events.gz').read_bytes()).decode()))


def density(h,n):
    return (1024*h+n//2)//n


def robust(l,r,n,c):
    lo=density(max(0,l+r-n),n)
    hi=density(min(l,r),n)
    if lo>hi:raise ValueError('empty support interval')
    return max(lo-c,min(0,hi-c))


def project(j,s,k):
    p=2*j+1
    y=k*s*p*(1024-p)
    d=(abs(y)+M)//(2*M)
    return max(0,min(511,j+(-d if y<0 else d)))


def train(rows):
    buckets=defaultdict(lambda:[0,0])
    for _,l,r,n,j,_,g,*_ in rows:
        if g not in (3,6):continue
        p=2*j+1;v=p*(1024-p)
        buckets[g,n][0]+=v*density(l*r,n*n)
        buckets[g,n][1]+=v
    centres={key:(h+w//2)//w for key,(h,w) in buckets.items()}
    u=v=0
    for _,l,r,n,j,b,g,*_ in rows:
        if (g,n) not in centres:continue
        s=robust(l,r,n,centres[g,n])
        p=2*j+1
        u+=s*(1024*b-p);v+=s*s*p*(1024-p)
    return centres,fit([dict(u=u,v=v)])


def drift(rows,fine):
    cells=defaultdict(Counter)
    for _,l,r,n,j,b,g,z,c,q,paid in rows:
        v=(2*j+1)*(1023-2*j)
        err=b*1024-2*j-1
        vals=cells[(g,n,j if fine else -1)]
        vals.update(w=v,h=v*z,r=err,t=err*z,drift=(z-c)*err)
    partial=0
    for a in cells.values():
        partial+=Fraction(a['w']*a['t']-a['h']*a['r'],a['w'])
    total=sum(a['drift'] for a in cells.values())
    return total,float(partial),float(total-partial)


def evaluate(name,rows,centres,k,fp):
    cost=counter=covered=changed=previous=hits=misses=0
    print(3,int(name in TRAIN),file=fp)
    for adj,l,r,n,j,b,g,z,c,_,prior in rows:
        counter+=(g,n) in centres
        s=robust(l,r,n,centres[g,n]) if (g,n) in centres else 0
        q=project(j,s,k)
        print(adj,l,r,n,j,b,s,q,file=fp)
        paid=PRICE[q][b]-PRICE[j][b]
        covered+=s!=0
        changed+=q!=j
        hits+=paid<0
        misses+=paid>0
        cost+=paid
        previous+=prior
    total,pure,offset=drift(rows,False)
    _,fine,_=drift(rows,True)
    return dict(name=name,training=int(name in TRAIN),events=len(rows),modeled=counter,covered=covered,changed=changed,
                wins=hits,losses=misses,R103_q15=previous,R104_q15=cost,R103_U=total,
                R103_within_area=pure,R103_offset=offset,R103_within_area_row=fine)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    dev={n:raw(n) for n in TRAIN}
    centres,(u,v,k)=train(dev[TRAIN[0]]+dev[TRAIN[1]])
    model=dict(training=TRAIN,inputs=[sha(R103/'traces'/n/'ok.json') for n in TRAIN],u=u,v=v,k=k,
               individual=[train(dev[n])[1][-1] for n in TRAIN],centres=[[g,n,c] for (g,n),c in sorted(centres.items())])
    WORK.mkdir(exist_ok=True,parents=True)
    publish_text(WORK/'model.json',json.dumps(model,indent=2)+'\n')
    vals=[];inputs={}
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        f=Path(tmp)/'witness'
        with f.open('x') as fp:
            for x,y in PRICE:print(0,x,y,file=fp)
            for g,n,c in model['centres']:print(1,g,n,c,file=fp)
            print(2,k,file=fp)
            for name in dict.fromkeys([*TRAIN,*a.names]):
                rows=dev[name] if name in dev else raw(name)
                rec=evaluate(name,rows,centres,k,fp)
                inputs[name]=sha(R103/'traces'/name/'ok.json')
                print(name,rec['changed'],round(rec['R103_q15']/32768,2),round(rec['R104_q15']/32768,2),flush=True)
                vals.append(rec)
        status=subprocess.check_output(['lake','env','lean','--run','CheckOverlapEnvelope.lean',str(f)],
                                       cwd=ROOT/'lean',text=True).strip()
        count=sum(r['events'] for r in vals);cost=sum(r['R104_q15'] for r in vals)
        if status!=f'events={count} u={u} v={v} k={k} delta_q15={cost}':raise ValueError(status)
        proof=sha(f)
    a.out.mkdir(parents=True,exist_ok=True)
    write_csv(a.out/'prices.csv',vals)
    publish_text(a.out/'identity.json',json.dumps(dict(model=model,inputs=inputs,proof=proof,checked=status,
        checker=sha(ROOT/'lean/CheckOverlapEnvelope.lean'),scope='fractional projection on R103 captured skip inputs only'),
        indent=2)+'\n')
    print(status,model['individual'])


if __name__=='__main__':main()
