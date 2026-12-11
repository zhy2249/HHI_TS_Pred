#!/usr/bin/env python3
"""Measure state-neutral exchanges against identical unchanged, encoder-only, hard-syndrome and soft-syndrome choices."""
import argparse
import csv
import json
import math
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np
from ts_grid_fit import TRAIN,native_table
from ts_r20_results import publish,write_csv
from ts_r20_window import sha

B=32768
MODES=('native','hard','soft')


def groups(w,n):
    d=w/n;m=json.loads((d/'identity.json').read_text())
    if sha(d/'observed.npz')!=m['observed']:raise ValueError('wrong swap measurements')
    rows=np.load(d/'observed.npz')['rows'];labels=defaultdict(list)
    for r in rows:labels[tuple(map(int,r[:6]))].append(r)
    if len(labels)!=m['sample_tus']:raise ValueError('missing sampled TU')
    result=[]
    for key,choices in labels.items():
        i,c,x,y,width,height=key;lam=Fraction.from_float(float.fromhex(m['lambdas'][i][c]));a=choices[0]
        if not all((r[10]==a[10] and r[11]==a[11] and r[15]==a[15] and r[12]==r[10] and r[13]==1-r[11]) for r in choices):
            raise ValueError('inconsistent same-TU syndrome or origin')
        def best(column):
            r=min(choices,key=lambda r:(int(r[column])*lam.numerator+int(r[19])*B*lam.denominator,int(r[20])))
            return (int(r[column]),int(r[19]),int(r[20]))
        label=int(c!=0),int(a[6]),int(width*height).bit_length()-1
        result.append((key,label,int(a[10]),int(a[11]),int(a[15]),best(16),best(17),lam))
    return result,m


def trial(one,gate,row,prices):
    key,label,klass,e,omit,full,removed,lamb=one;ra=0;alt=full
    if gate=='native':
        pass
    elif gate=='hard' and klass>=1:
        return (omit,0,-1) if not e else removed
    elif ((gate=='all' and klass>=1) or (gate=='bypass' and klass==2)):
        ra=omit+int(prices[row,e])
        alt=(removed[0]+int(prices[row,1-e]),removed[1],removed[2])
    chosen=(alt[0]-ra)*lamb.numerator+B*alt[1]*lamb.denominator<0
    return alt if chosen else (ra,0,-1)


def total(items,gate,j,p):
    v=0.;changed=0;r=0;d=0.
    for t in items:
        rate,sse,k=trial(t,gate,j,p);r+=rate/B;d+=sse/float(t[-1]);changed+=k>=0
    return r,d,changed


def curves(samples,p):
    out={}
    for t in samples:out.setdefault(t[1],[]).append(t)
    data={}
    for key,ts in out.items():
        # Work within each picture/lambda: exact integer tests select a swap.
        # The final finite log-rate row is ranked by measured fractional price + source SSE/lambda.
        ret={}
        for gate in ('native','hard','all','bypass'):
            size=1 if gate in ('native','hard') else 512;val=np.zeros(size,dtype=float)
            for t in ts:
                k,_,klass,e,omit,full,removed,lam=t
                if gate=='hard':
                    r,d,_=(omit,0,-1) if not e else removed;val[0]+=r/B+d/float(lam);continue
                enabled=(gate=='all' or (gate=='bypass' and klass==2))
                if enabled:
                    a=omit+p[:,e];b=removed[0]+p[:,1-e];s=removed[1]
                else:
                    a=0;b=full[0];s=full[1]
                threshold=(s*B*lam.denominator)//lam.numerator
                val+=np.where(b+threshold<a,np.asarray(b)/B+s/float(lam),np.asarray(a)/B)
            ret[gate]=val
        data[key]=ret
    return data


def fit(cases,bits,names):
    labels=set().union(*(cases[n] for n in names));model={}
    for key in labels:
        subset=[n for n in names if key in cases[n]]
        base=sum(cases[n][key]['native'][0]/bits[n] for n in subset)
        best=(float(base),0,0);sel=['native',-1]
        for idx,gate in enumerate(('hard','all','bypass'),1):
            scores=sum(cases[n][key][gate]/bits[n] for n in subset)
            j=int(np.argmin(scores));fee=10/(8*np.mean([bits[n] for n in names]))
            criterion=(float(scores[j])+fee,idx,j)
            if criterion<best:best=criterion;sel=[gate,j]
        model[' '.join(map(str,key))]=sel
    return model


def evaluate(w,names,model,role,prices):
    rows=[]
    for n in names:
        choices,m=groups(w,n)
        for start in (0,1):
            ts=[v for v in choices if v[0][0]>=start];den=sum(m['bits'][start:])
            for label in ('encoder_only','hard','joint'):
                rs=0.;ds=0.;changed=0;hidden=0
                for t in ts:
                    gate,j=('native',0) if label=='encoder_only' else ('hard',0) if label=='hard' else model.get(' '.join(map(str,t[1])),['native',0])
                    r,d,k=trial(t,gate,j,prices);rs+=r/B;ds+=d/float(t[-1]);changed+=k>=0
                    hidden+=gate in ('all','hard') or (gate=='bypass' and t[2]==2)
                rows.append(dict(name=n,role=role,strategy=label,first_poc=start,sampled_tus=len(ts),swapped=changed,
                  hidden=hidden,anchor_bits=den,sample_R_bits=rs,sample_D_bits=ds,sample_J_pct=100*(rs+ds)/den,
                  eightfold_sampling_projection_pct=800*(rs+ds)/den))
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['train','test','inspect'])
    p.add_argument('names',nargs='*');p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--frozen',type=Path)
    a=p.parse_args();w=a.work.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);p0=native_table()
    names=TRAIN if a.action=='train' else a.names
    if a.action=='test':
        path=a.frozen;rows=evaluate(w,names,json.loads(path.read_text()),'heldout',p0)
    else:
        mats={};bits={}
        for n in names:
            v,m=groups(w,n);mats[n]=curves(v,p0);bits[n]=sum(m['bits'])
        model=fit(mats,bits,names);path=out/'frozen.json';publish(path,json.dumps(model,sort_keys=True,separators=(',',':'))+'\n')
        rows=evaluate(w,names,model,'development' if a.action=='train' else 'in_sample',p0)
        if a.action=='train':
            for n in names:rows.extend(evaluate(w,[n],fit(mats,bits,[v for v in names if v!=n]),'leave_one_out',p0))
    write_csv(out/'points.csv',rows);publish(out/'identity.json',json.dumps(dict(frozen=sha(path),inputs={n:sha(w/n/'identity.json') for n in names}),indent=2)+'\n')


if __name__=='__main__':main()
