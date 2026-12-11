#!/usr/bin/env python3
"""Choose the native or captured terminal path with actual encoder lambda, integer source SSE, and full local residual prices."""
import argparse
import csv
import gzip
import json
import math
from pathlib import Path

import numpy as np
from ts_grid_fit import TRAIN,native_table
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r31_report import arm

BIT=32768
GATES=('all','bypass')
# Observed columns: POC, component, x,y,w,h,DQ,intra, changed, permitted, A_gate,A_error,
# H_gate,H_error,last, A_omit, H_full, H_omit, old sign payload, actual prefilter delta SSE.
def gather(w,name,inv,rate,dist,proof,shadow):
    path=w/name;path.mkdir(exist_ok=True);identity=path/'identity.json';sp=shadow/name/'ok.json';sm=json.loads(sp.read_text())
    din=inv/name/'events_1.txt';rp=rate/name/'trace.txt'
    verifiedD=next(z for z in json.loads((dist/'identity.json').read_text()) if z['name']==name)
    verifiedR=next(z for z in json.loads((proof/'identity.json').read_text()) if z['name']==name)
    if sha(din)!=verifiedD['trace'] or sha(rp)!=verifiedR['trace'] or verifiedR['input']!=sm['anchor']:raise ValueError('unmatched actual spans')
    delta={}
    for l in din.read_text().splitlines():
        if l.startswith('R54_D '):
            *k,v=map(int,l.split()[1:]);key=tuple(k)
            if key in delta:raise ValueError('duplicate source block')
            delta[key]=v
    rows=[];seen=set()
    for line in rp.read_text().splitlines():
        if not line.startswith('R54_R '):continue
        x=list(map(int,line.split()[1:]));k=tuple(x[:6])
        if k in seen or len(x)!=19 or bool(x[8])!=(k in delta):raise ValueError('missing or duplicate local D/R pair')
        if not x[8] and (x[16]!=0 or x[15]!=x[17] or x[10:12]!=x[12:14]):raise ValueError('unaltered signed rate mismatch')
        seen.add(k);rows.append(x+[delta.get(k,0)])
    if not delta.keys()<=seen:raise ValueError('lost edits')
    f=path/'observed.npz';obs=np.array(rows,dtype=np.int64)
    if not f.exists():np.savez_compressed(f,rows=obs)
    elif not np.array_equal(np.load(f)['rows'],obs):raise ValueError('stale cost observations')
    ref=ROOT/'runs/ts_r52/census'/name/'identity.json';bm=json.loads(ref.read_text())
    from ts_native_rd_reference import original as original_rd
    _,native,origin=original_rd(name,sm['anchor'])
    if not origin or bm['stream']!=sm['anchor']:raise ValueError('unmatched original lambdas')
    lam=[[native[i,c].hex() for c in range(3)] for i in range(32)]
    pay=sm['hashes']['edits.txt.gz']
    publish(identity,json.dumps(dict(name=name,source=sm['anchor'],data=sha(f),shadow_receipt=sha(sp),sparse=pay,
         actual_inverse=sha(din),actual_rates=sha(rp),bits=bm['bits'],lambdas=lam),indent=2)+'\n')


def load(w,n):
    p=w/n;m=json.loads((p/'identity.json').read_text())
    if m['data']!=sha(p/'observed.npz'):raise ValueError('source costs changed')
    x=np.load(p/'observed.npz')['rows']
    lam=[[float.fromhex(h).as_integer_ratio() for h in row] for row in m['lambdas']]
    fractions={}
    for i,c in set(map(tuple,x[:,:2])):
        num,den=lam[i][c];div=math.gcd(num,den*BIT);fractions[i,c]=(den*BIT//div,num//div)
    W=math.lcm(*(d for _,d in fractions.values()))
    floor=np.array([(int(a[-1])*fractions[tuple(a[:2])][0])//fractions[tuple(a[:2])][1] for a in x],dtype=np.int64)
    return x,floor,W,fractions,m


def label(x):return (int(x[1]!=0),int(x[6]),int(x[4]*x[5]).bit_length()-1)


def consider(x,floor,gate,prices,small=False):
    n=len(x)
    if gate=='native':
        ra=np.zeros((n,len(prices)),dtype=np.int64);rh=np.broadcast_to(x[:,16,None],ra.shape)
    else:
        threshold=1 if gate=='all' else 2
        a=x[:,10]>=threshold;h=x[:,12]>=threshold
        ra=np.where(a[:,None],x[:,15,None]+prices.T[x[:,11]],0)
        rh=np.where(h[:,None],x[:,17,None]+prices.T[x[:,13]],x[:,16,None])
    use=x[:,9,None].astype(bool) & (rh+floor[:,None]<ra)
    if small:use[:]=False
    return np.where(use,rh,ra),np.where(use,x[:,19,None],0),use


def matrix(x,floor,W,fractions,prices):
    labels=[label(r) for r in x];out={}
    for key in set(labels):
        indices=np.array([i for i,v in enumerate(labels) if v==key]);m={}
        for gate in ('native',*GATES):
            grid=prices[:1] if gate=='native' else prices
            v=[0]*len(grid)
            for start in range(0,len(indices),512):
                ix=indices[start:start+512];sub=x[ix];rate,ds,_=consider(sub,floor[ix],gate,grid)
                subtotal=[int(z)*W for z in rate.sum(axis=0)]
                for i,c in set(map(tuple,sub[:,:2])):
                    n,d=fractions[i,c];factor=n*(W//d)
                    dsum=ds[(sub[:,0]==i)&(sub[:,1]==c)].sum(axis=0)
                    for j,z in enumerate(dsum):subtotal[j]+=int(z)*factor
                for j,score in enumerate(subtotal):v[j]+=score
            m[gate]=v
        out[key]=m
    return out


def fit(mats,den,bits,names,allow=GATES):
    model={};labels=set().union(*(mats[n] for n in names));nb=sum(bits[n] for n in names)
    common=math.lcm(nb,*(den[n] for n in names));scale={n:common//den[n] for n in names}
    fee=10*BIT*len(names)*(common//nb)
    for k in labels:
        ns=[n for n in names if k in mats[n]]
        baseline=sum(mats[n][k]['native'][0]*scale[n] for n in ns)
        best=(baseline,0,0);select=['native',-1]
        for priority,gate in enumerate(allow,1):
            for j in range(512):
                z=sum(mats[n][k][gate][j]*scale[n] for n in ns)+fee
                if (z,priority,j)<best:best=(z,priority,j);select=[gate,j]
        model[' '.join(map(str,k))]=select
    return model


def report(w,names,model,role,selection=None,shadow=None):
    p=native_table();rows=[];ids=[]
    for n in names:
        x,fl,W,fr,meta=load(w,n);labels=[label(v) for v in x]
        for strategy in ('encoder_only','syntax_only','joint'):
            rates=np.zeros(len(x),dtype=np.int64);ds=np.zeros_like(rates);changes=np.zeros(len(x),dtype=bool);coded=0
            for k in set(labels):
                ix=np.array([i for i,v in enumerate(labels) if v==k])
                gate,j=model.get(' '.join(map(str,k)),['native',-1])
                if strategy=='encoder_only':gate='native';j=0
                if gate=='native':j=0
                else:coded+=len(ix)
                r,d,t=consider(x[ix],fl[ix],gate,p[j:j+1],strategy=='syntax_only')
                rates[ix],ds[ix],changes[ix]=r[:,0],d[:,0],t[:,0]
            for start in (0,1):
                taken=x[:,0]>=start;den=sum(meta['bits'][start:]);eq=0.
                for (poc,c),(num,div) in fr.items():
                    if poc>=start:eq+=int(ds[(x[:,0]==poc)&(x[:,1]==c)].sum())*num/div/BIT
                rb=int(rates[taken].sum())/BIT
                cflags=np.array([model.get(' '.join(map(str,k)),['native',-1])[0]!='native' for k in labels])
                rows.append(dict(name=n,role=role,strategy=strategy,first_poc=start,tus=int(taken.sum()),allowed=int(x[taken,9].sum()),
                     new_syntax_tus=int((taken&cflags).sum()) if strategy!='encoder_only' else 0,choose_H=int(changes[taken].sum()),R_bits=rb,
                     prefilter_D_equivalent_bits=eq,anchor_bits=den,prefilter_J_pct=100*(rb+eq)/den))
            if selection is not None and strategy in ('encoder_only','joint'):
                sp=shadow/n/'ok.json';s=json.loads(sp.read_text());file=sp.parent/s['attempt']/'edits.txt.gz'
                if sha(sp)!=meta['shadow_receipt'] or sha(file)!=meta['sparse']:raise ValueError('selection input changed')
                keys=set(tuple(v[:6]) for v in x[changes])
                raw=gzip.decompress(file.read_bytes()).decode().splitlines()
                subset=[line for line in raw if line and tuple(map(int,line.split()[:6])) in keys]
                if len(subset)!=len(keys):raise ValueError('sparse selection mismatch')
                target=selection/strategy;target.mkdir(parents=True,exist_ok=True);dst=target/(n+'.txt.gz')
                packed=gzip.compress(('\n'.join(subset)+'\n').encode(),mtime=0)
                if dst.exists() and dst.read_bytes()!=packed:raise ValueError('selection already exists with different states')
                dst.write_bytes(packed);ids.append(dict(name=n,strategy=strategy,source=meta['sparse'],selected=sha(dst),tus=len(subset)))
    return rows,ids


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['gather','train','test','select','individual'])
    p.add_argument('names',nargs='*');p.add_argument('--work',required=True,type=Path);p.add_argument('--out',type=Path)
    p.add_argument('--inverse',type=Path);p.add_argument('--price',type=Path);p.add_argument('--distortion',type=Path);p.add_argument('--proof',type=Path)
    p.add_argument('--frozen',type=Path);p.add_argument('--shadow',type=Path,default=ROOT/'runs/ts_r52/shadow')
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    if a.action=='gather':
        for n in a.names:gather(w,n,a.inverse,a.price,a.distortion,a.proof,a.shadow)
        return
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);grid=native_table()
    if a.action in ('train','individual'):
        names=TRAIN if a.action=='train' else a.names;maps={};den={};bits={}
        for n in names:
            x,fl,scale,fr,m=load(w,n);maps[n]=matrix(x,fl,scale,fr,grid);bits[n]=sum(m['bits']);den[n]=scale*bits[n]
        model=fit(maps,den,bits,names);path=out/'frozen.json';publish(path,json.dumps(model,sort_keys=True,separators=(',',':'))+'\n')
        rows,_=report(w,names,model,'development' if a.action=='train' else 'individual')
        if a.action=='train':
            for n in names:
                alt=fit(maps,den,bits,[v for v in names if v!=n]);rr,_=report(w,[n],alt,'leave_one_out');rows.extend(rr)
            for gate in GATES:
                alt=fit(maps,den,bits,names,(gate,));rr,_=report(w,names,alt,'development_'+gate);rows.extend(rr)
    else:
        names=a.names;path=a.frozen;model=json.loads(path.read_text())
        rows,ids=report(w,names,model,'selected' if a.action=='select' else 'heldout',out if a.action=='select' else None,a.shadow)
        if a.action=='select':publish(out/'subsets.json',json.dumps(ids,indent=2)+'\n')
    write_csv(out/'points.csv',rows);publish(out/'identity.json',json.dumps(dict(frozen=sha(path),sources={n:sha(w/n/'identity.json') for n in names}),indent=2)+'\n')


if __name__=='__main__':main()
