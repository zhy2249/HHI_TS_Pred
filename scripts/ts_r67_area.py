#!/usr/bin/env python3
"""Fit a finite area-partition tree in integer native CABAC cost and test it on registered unseen windows."""
import argparse
import csv
import hashlib
import json
import os
import subprocess
from pathlib import Path
import numpy as np
from check_bugfix_anchor import check_log
from ts_grid_fit import TRAIN,native_table
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r48_paired import FEE,select
from ts_r61_reference import build
from ts_r62_zero import instrument as gates,load as gatehist
from ts_support_fit import charge,odds_rows

BIT=32768
MODES=('prior','area','joint')


def instrument(name,src,wire=False):
    return '#define TS_R67 1\n'+gates(name,src,wire)


def collect(w,n,basis):
    _,ref=read_arm(folder(n),'reference');d=w/n;d.mkdir(exist_ok=True);rec=d/'identity.json';f=d/'area.npz';decoder=sha(w/'DecoderApp');stream=sha(ref/'stream.bin')
    if rec.exists():
        m=json.loads(rec.read_text())
        if (m['stream'],m['decoder'],m['hist'])!=(stream,decoder,sha(f)):raise ValueError('different area observations')
        return
    with (d/'decode.log').open('w') as dst:
        rr=subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],stdout=dst,stderr=subprocess.PIPE,text=True,check=True)
    md,rd=check_log(ref/'encode.log',32,False,False)
    if md!=check_log(d/'decode.log',32,True,True)[0]:raise ValueError('original decoded output changed')
    samples=[];h=np.zeros((2,5,17,6,512,2),dtype=np.int64)
    for line in rr.stderr.splitlines():
        if line.startswith('R67_H '):
            i,fam,nclass,k,j,z,b=map(int,line.split()[1:]);h[i,fam,nclass,k,j]=z,b
        elif line.startswith('R67_V '):samples.append(line[6:])
    old,b0=gatehist(basis,n)
    if b0['stream']!=stream or not np.array_equal(old,h.sum(axis=2)):raise ValueError('unaccounted native support gate or prior layout')
    witness=d/'witness.txt';publish(witness,'\n'.join(samples)+'\n')
    lean=subprocess.check_output(['lake','env','lean','--run','CheckAreaEvidence.lean',str(witness)],cwd=ROOT/'lean',text=True).strip()
    np.savez_compressed(f,hist=h)
    publish(rec,json.dumps(dict(name=n,stream=stream,decoder=decoder,hist=sha(f),md5=len(md),basis=sha(basis/n/'identity.json'),lean=lean,
        no_grid=int(h[:,:,16].sum()),bits=[int(v[0]) for v in rd.values()],trace=hashlib.sha256(rr.stderr.encode()).hexdigest()),indent=2)+'\n')


def load(w,n):
    d=w/n;m=json.loads((d/'identity.json').read_text());file=d/'area.npz'
    if sha(file)!=m['hist']:raise ValueError('stale native areas')
    return np.load(file)['hist'],m


def scalar(cost):
    total=cost+BIT+FEE[255:766]
    i=min(range(511),key=lambda k:(int(total[k]),abs(k-255),k))
    return i-255,int(total[i])


def leaf(cost,f,with_prior):
    shift,price=scalar(cost.sum(axis=0));params=[shift]*6;price+=BIT
    if with_prior:
        zero=np.zeros(5,dtype=int)
        v=select(cost[:5],zero) if f==0 else select(cost[:5][::-1],zero)[::-1]
        alone,single=scalar(cost[5]);p=BIT+single+sum(int(cost[k,i+255])+BIT+int(FEE[i+510]) for k,i in enumerate(v))
        if p<price:price=p;params=v.tolist()+[alone]
    return price,params


def tree(cost,f,mode,lo=0,hi=16):
    price,params=leaf(cost[lo:hi].sum(axis=0),f,mode!='area')
    if hi-lo>1 and mode!='prior':
        price+=BIT  # A nonterminal stop emits the same split/stop flag as a fork.
        mid=(hi+lo)//2;a,left=tree(cost,f,mode,lo,mid);b,right=tree(cost,f,mode,mid,hi)
        if BIT+a+b<price:return BIT+a+b,left+right
    return price,[dict(lo=lo,hi=hi,shifts=params)]


def fit(h):
    price=charge(h.sum(axis=0)[:,:16],native_table(),odds_rows());result={}
    for mode in MODES:
        tab=np.zeros((5,16,6),dtype=int);trees=[]
        for f in range(5):
            rate,chosen=tree(price[f],f,mode);trees.append(dict(family=f,training_cost=rate,leaves=chosen))
            for v in chosen:tab[f,v['lo']:v['hi']]=np.asarray(v['shifts'])
        result[mode]=dict(table=tab.tolist(),trees=trees)
    return result


def report(w,model,names,role):
    rows=[];details=[];prices=native_table();idx=odds_rows()
    for n in names:
        hist,m=load(w,n)
        for mode,entry in model.items():
            table=np.asarray(entry['table']);delta=prices[idx[table+255]]-prices
            for start in (0,1):
                h=hist[start:].sum(axis=0)[:,:16];den=sum(m['bits'][start:]);d=(h*delta).sum(axis=(3,4))
                for f in range(5):
                    for g in range(11):
                        hh=h[f,g];details.append(dict(name=n,role=role,model=mode,first_poc=start,family=f,size_band=g,
                             events=int(hh.sum()),ones=int(hh[...,1].sum()),baseline=int((hh*prices).sum()),delta_frac=int(d[f,g].sum())))
                for scope,sl in [('all',slice(None)),('skip',slice(0,1)),('CBF',slice(1,None))]:
                    v=int(d[sl].sum());rows.append(dict(name=n,role=role,model=mode,first_poc=start,scope=scope,
                        events=int(h[sl].sum()),delta_frac=v,anchor_bits=den,J_pct=100*v/32768/den))
    return rows,details


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('collect','fit','score','wire'));p.add_argument('names',nargs='*')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--frozen',type=Path)
    p.add_argument('--basis',type=Path,default=ROOT/'runs/ts_r62/counts');p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--model',choices=MODES,default='joint');a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=(a.out or w).resolve();out.mkdir(parents=True,exist_ok=True)
    if a.action=='collect':
        if not (w/'DecoderApp').exists():build(a.build.resolve(),w,instrument)
        for n in a.names:collect(w,n,a.basis)
    elif a.action=='fit':
        hs={n:load(w,n)[0] for n in TRAIN};model=fit(sum(hs.values()));table_ids={}
        for mode,entry in model.items():
            f=out/(mode+'.txt');tab=np.asarray(entry['table']).reshape(-1,6)
            publish(f,'\n'.join(' '.join(map(str,row)) for row in tab)+'\n');table_ids[mode]=sha(f)
        publish(out/'frozen.json',json.dumps(dict(model=model,tables=table_ids,coding='v2_prefix_stop_and_split',training=list(TRAIN),receipts={n:sha(w/n/'identity.json') for n in TRAIN}),separators=(',',':'))+'\n')
        rows,ds=report(w,model,TRAIN,'development')
        for n in TRAIN:
            r,s=report(w,fit(sum(h for k,h in hs.items() if k!=n)),[n],'leave_one_out');rows+=r;ds+=s
        write_csv(out/'points.csv',rows);write_csv(out/'families.csv',ds)
    elif a.action=='score':
        x=json.loads((a.frozen/'frozen.json').read_text())
        if set(a.names)&set(x['training']):raise ValueError('dependent area test')
        rows,stats=report(w,x['model'],a.names,'heldout')
        write_csv(out/'points.csv',rows);write_csv(out/'families.csv',stats)
        publish(out/'identity.json',json.dumps(dict(frozen=sha(a.frozen/'frozen.json'),receipts={n:sha(w/n/'identity.json') for n in a.names}),indent=2)+'\n')
    else:
        from ts_wire_replay import build_probe,run_case
        m=json.loads((a.frozen/'frozen.json').read_text());pf=a.frozen/(a.model+'.txt')
        if m['tables'][a.model]!=sha(pf):raise ValueError('different area prior')
        os.environ['HHI_R67_TABLE']=str(pf.resolve())
        if not (w/'DecoderApp').is_file():build_probe(a.build.resolve(),w,ordinary='area_gate')
        rows=[]
        for n in a.names:rows+=run_case(w,out,folder(n),None,policies=(0,4,8,12),profile='area_gate_'+a.model)
        write_csv(out/'wire.csv',rows);publish(out/'identity.json',json.dumps(dict(model=a.model,frozen=sha(pf),probe=sha(w/'DecoderApp'),streams={n:sha(w/n/'wire_m0.bin') for n in a.names}),indent=2)+'\n')


if __name__=='__main__':main()
