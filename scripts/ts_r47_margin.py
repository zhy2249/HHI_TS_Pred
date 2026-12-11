#!/usr/bin/env python3
"""Fit monotone probabilities for actual confidence available at sign reconstruction, separately price transport."""
import argparse
import csv
import json
import subprocess
from pathlib import Path

import numpy as np
from check_bugfix_anchor import check_log
from ts_grid_fit import TRAIN,native_table
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r46_boundary import build_decoder

MODES=('pooled','margin','remaining')
# Primary trace collection stores one row per occupied POC/family/remaining/confidence, without TU payloads.
def collect(work,name):
    _,ref=read_arm(folder(name),'reference');dest=work/name;dest.mkdir(exist_ok=True)
    file=dest/'observed.npz';rec=dest/'identity.json'
    if rec.exists():
        v=json.loads(rec.read_text())
        if v['stream']!=sha(ref/'stream.bin') or v['observed']!=sha(file) or v['decoder']!=sha(work/'DecoderApp'):raise ValueError('wrong margin corpus')
        return
    with (dest/'decode.log').open('w') as dst:
        result=subprocess.run([str(work/'DecoderApp'),'-b',str(ref/'stream.bin')],stdout=dst,stderr=subprocess.PIPE,text=True,check=True)
    native,rd=check_log(ref/'encode.log',32,False,False)
    if native!=check_log(dest/'decode.log',32,True,True)[0]:raise ValueError('reference samples changed')
    h=np.asarray([list(map(int,l[6:].split())) for l in result.stderr.splitlines() if l.startswith('R47_H ')],dtype=np.int64)
    if not h.size or max(h[:,1])>=8 or min(h[:,2])<1 or max(h[:,2])>8 or max(h[:,3])>=16:raise ValueError('out-of-range confidence')
    expect=list(csv.DictReader((ROOT/'runs/ts_r45/counts'/name/'pictures.csv').open()))
    for poc in rd:
        r=[v for v in expect if int(v['poc'])==poc]
        if h[h[:,0]==poc,4:].sum(axis=0).tolist()!=[sum(int(v[k]) for v in r) for k in ('bins','ones','native_frac')]:
            raise ValueError('native entropy and reconstruction event populations differ')
    np.savez_compressed(file,rows=h);path=dest/'states.txt'
    publish(path,'\n'.join(l[6:] for l in result.stderr.splitlines() if l.startswith('R47_V '))+'\n')
    lean=subprocess.check_output(['lake','env','lean','--run','CheckSignMargin.lean',str(path)],cwd=ROOT/'lean',text=True).strip()
    publish(rec,json.dumps(dict(name=name,decoder=sha(work/'DecoderApp'),stream=sha(ref/'stream.bin'),observed=sha(file),
        bits=[int(x[0]) for x in rd.values()],md5=len(native),lean=lean),indent=2)+'\n')


def load(work,name):
    d=work/name;meta=json.loads((d/'identity.json').read_text())
    if sha(d/'observed.npz')!=meta['observed']:raise ValueError('wrong margin point')
    return np.load(d/'observed.npz')['rows'],np.array(meta['bits'])


def hist(rows):
    h=np.zeros((8,8,16,2),dtype=np.int64)
    for _,f,r,g,n,b,_ in rows:h[f,r-1,g]+=(n-b,b)
    return h


def monotone(h,prices,parent):
    # One prior observation at each confidence cell, split between zero and
    # one in the proportions of the parent midpoint. Scale everything by 1024.
    weights=1024*h + np.array([1023-2*parent,2*parent+1])
    return solve_native(weights,prices)


def fit(h):
    p=native_table();models={m:np.zeros((8,8,16),dtype=int) for m in MODES}
    for f in range(8):
        all=h[f].sum(axis=(0,1))
        # Native magnitude/channel/prediction semantics are the coarsest family.
        pooled=int(np.argmin((2*all+1)@p.T))
        models['pooled'][f]=pooled
        shared=monotone(h[f].sum(axis=0),p,pooled);models['margin'][f]=shared
        for rem in range(8):
            group=h[f,rem]
            # Three predetermined states: final decision, one future sign,
            # and at least two future signs. Tails share the available data.
            if rem>=2:group=h[f,2:].sum(axis=0)
            if group.sum()==0:
                models['remaining'][f,rem]=shared
            else:
                # A parent confidence cell regularizes the sparse subfamily.
                scaled=1024*group + np.column_stack([1023-2*np.array(shared),2*np.array(shared)+1])
                models['remaining'][f,rem]=solve_native(scaled,p)
    return {k:v.tolist() for k,v in models.items()}


def solve_native(weights,prices):
    costs=weights @ prices.T;tail=np.zeros(512,dtype=np.int64);back=[]
    for local in costs[::-1]:
        total=local+tail;best=np.minimum.accumulate(total)
        change=np.r_[True,best[1:]<best[:-1]]
        back.append(np.maximum.accumulate(np.where(change,np.arange(512),0)));tail=best
    cap=511;result=[]
    for b in back[::-1]:cap=int(b[cap]);result.append(cap)
    return result


def report(w,names,models,role):
    p=native_table();points=[];pics=[]
    for name in names:
        rows,bits=load(w,name)
        for mode,tab in models.items():
            t=np.asarray(tab);agg=np.zeros((32,8,3),dtype=np.int64)
            for poc,f,r,g,n,ones,base in rows:
                px=p[t[f,r-1,g]]
                agg[poc,f]+=[n,base,(n-ones)*px[0]+ones*px[1]]
            for poc in range(32):
                n0,a,v=map(int,agg[poc].sum(axis=0))
                pics.append(dict(name=name,role=role,mode=mode,poc=poc,bins=n0,native_frac=a,side_frac=v,picture_bits=int(bits[poc])))
            for start in (0,1):
                den=int(bits[start:].sum())
                for label,idx in [('all',range(8)),('Y',range(4)),('CbCr',range(4,8))]:
                    n0,a,v=map(int,agg[start:,list(idx)].sum(axis=(0,1)))
                    delta=v-a
                    points.append(dict(name=name,role=role,mode=mode,first_poc=start,component=label,bins=n0,anchor_bits=den,
                        native_frac=a,side_frac=v,pct_excluding_transport=100*delta/32768/den,
                        pct_if_40_bits_per_au=100*(delta/32768+(32-start)*40)/den if label=='all' else ''))
    return points,pics


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['collect','train','test'])
    p.add_argument('names',nargs='*');p.add_argument('--work',required=True,type=Path);p.add_argument('--out',type=Path)
    p.add_argument('--frozen',type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    if a.action=='collect':
        if not (w/'DecoderApp').is_file():build_decoder(a.build.resolve(),w,['TS_R47_CONFIDENCE'])
        for name in a.names:collect(w,name)
        return
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.action=='train':
        names=TRAIN;counts={n:hist(load(w,n)[0]) for n in names};models=fit(sum(counts.values()));path=out/'frozen.json'
        publish(path,json.dumps(models,separators=(',',':'))+'\n');rows,details=report(w,names,models,'development')
        for name in names:
            model=fit(sum(v for n,v in counts.items() if n!=name));a1,b=report(w,[name],model,'leave_one_out');rows.extend(a1);details.extend(b)
    else:
        names=a.names;path=a.frozen;rows,details=report(w,names,json.loads(path.read_text()),'heldout')
    write_csv(out/'points.csv',rows);write_csv(out/'pictures.csv',details)
    publish(out/'identity.json',json.dumps(dict(inputs={n:sha(w/n/'identity.json') for n in names},frozen=sha(path)),indent=2)+'\n')


if __name__=='__main__':main()
