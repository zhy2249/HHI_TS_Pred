#!/usr/bin/env python3
"""Split the reference zero class by previously transmitted skip decisions."""
import argparse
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
from ts_r62_zero import fit as gatefit,instrument as gates,load as gatehist
from ts_support_fit import charge,odds_rows


def instrument(name,src,wire=False):
    return '#define TS_R64 1\n'+gates(name,src,wire)


def collect(w,n,basis):
    _,ref=read_arm(folder(n),'reference');d=w/n;d.mkdir(exist_ok=True);rec=d/'identity.json';f=d/'hist.npz';decoder=sha(w/'DecoderApp');stream=sha(ref/'stream.bin')
    if rec.exists():
        m=json.loads(rec.read_text())
        if (m['stream'],m['decoder'],m['hist'])!=(stream,decoder,sha(f)):raise ValueError('wrong ternary population')
        return
    with (d/'decode.log').open('w') as dst:
        proc=subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],stdout=dst,stderr=subprocess.PIPE,text=True,check=True)
    md,rd=check_log(ref/'encode.log',32,False,False)
    if md!=check_log(d/'decode.log',32,True,True)[0]:raise ValueError('different source reconstruction')
    hist=np.zeros((5,5,512,2),dtype=np.int64);samples=[]
    for ln in proc.stderr.splitlines():
        if ln.startswith('R64_H '):
            i,j,slot,a,b=map(int,ln.split()[1:]);hist[i,j,slot]=a,b
        if ln.startswith('R64_V '):samples.append(ln[6:])
    prev,old=gatehist(basis,n)
    if old['stream']!=stream or not np.array_equal(hist.sum(axis=1),prev[:,0,:5].sum(axis=0)):raise ValueError('different marginal in the binary reference experiment')
    np.savez_compressed(f,hist=hist);wit=d/'witness.txt';publish(wit,'\n'.join(samples)+'\n')
    proof=subprocess.check_output(['lake','env','lean','--run','CheckTemporalSkip.lean',str(wit)],cwd=ROOT/'lean',text=True).strip()
    publish(rec,json.dumps(dict(name=n,stream=stream,decoder=decoder,hist=sha(f),baseline=sha(basis/n/'identity.json'),md5=len(md),lean=proof,
        bits=[int(r[0]) for r in rd.values()],trace=hashlib.sha256(proc.stderr.encode()).hexdigest()),indent=2)+'\n')


def load(w,n):
    d=w/n;m=json.loads((d/'identity.json').read_text());f=d/'hist.npz'
    if m['hist']!=sha(f):raise ValueError('different reference classes')
    return np.load(f)['hist'],m


def conditional(costs,parent):
    parent=np.asarray(parent)
    win=select(costs[::-1],parent[::-1])[::-1]
    base=sum(int(c[i+255]) for c,i in zip(costs,parent))
    opt=sum(int(c[j+255])+int(FEE[j-i+510]) for c,i,j in zip(costs,parent,win))
    return win if opt<base else parent


def fit(h,previous):
    costs=charge(h,native_table(),odds_rows())
    root=previous['pooled'][0][0]
    prev=np.repeat(np.array(previous['support'][0])[:,None],5,axis=1)
    skip=np.tile(conditional(costs.sum(axis=0),np.full(5,root,dtype=int)),(5,1))
    both=np.stack([conditional(costs[i],prev[i]) for i in range(5)])
    return dict(nonzero=prev.tolist(),skip=skip.tolist(),joint=both.tolist())


def report(w,models,names,role):
    rows=[];parts=[];prices=native_table();grid=odds_rows()
    for n in names:
        h,m=load(w,n);den=sum(m['bits'])
        for label,table in models.items():
            z=np.asarray(table);cost=(h*(prices[grid[z+255]]-prices)).sum(axis=(2,3))
            rows.append(dict(name=n,role=role,model=label,eligible=int(h.sum()),anchor_bits=den,
                delta_frac=int(cost.sum()),J_pct=100*int(cost.sum())/32768/den))
            for i in range(5):
                for j in range(5):
                    v=h[i,j];parts.append(dict(name=n,role=role,model=label,nonzero_band=i,skip_band=j,shift=int(z[i,j]),
                        bins=int(v.sum()),ones=int(v[:,1].sum()),native_frac=int((v*prices).sum()),delta_frac=int(cost[i,j])))
    return rows,parts


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('collect','fit','score','wire'));p.add_argument('names',nargs='*')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--basis',type=Path,default=ROOT/'runs/ts_r62/counts')
    p.add_argument('--gate',type=Path,default=ROOT/'docs/experiments/results/r62_zero/development');p.add_argument('--out',type=Path);p.add_argument('--frozen',type=Path)
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=(a.out or w).resolve();out.mkdir(parents=True,exist_ok=True)
    prior=json.loads((a.gate/'frozen.json').read_text())
    if a.action=='collect':
        if not (w/'DecoderApp').exists():build(a.build.resolve(),w,instrument)
        for n in a.names:collect(w,n,a.basis)
    elif a.action=='fit':
        hist={n:load(w,n)[0] for n in TRAIN};bases={n:gatehist(a.basis,n)[0] for n in TRAIN}
        if gatefit(sum(bases.values()))!=prior['model']:raise ValueError('wrong antecedent gate estimator')
        model=fit(sum(hist.values()),prior['model']);t=out/'table.txt';publish(t,'\n'.join(' '.join(map(str,row)) for row in model['joint'])+'\n')
        publish(out/'frozen.json',json.dumps(dict(model=model,training=list(TRAIN),gate=sha(a.gate/'frozen.json'),table=sha(t),receipts={n:sha(w/n/'identity.json') for n in TRAIN}),indent=2)+'\n')
        rows,detail=report(w,model,TRAIN,'development')
        for n in TRAIN:
            parent=gatefit(sum(h for k,h in bases.items() if k!=n));sub=fit(sum(h for k,h in hist.items() if k!=n),parent)
            r,d=report(w,sub,[n],'leave_one_out');rows+=r;detail+=d
        write_csv(out/'points.csv',rows);write_csv(out/'bands.csv',detail)
    elif a.action=='score':
        m=json.loads((a.frozen/'frozen.json').read_text())
        if set(a.names)&set(m['training']):raise ValueError('development sample in heldout')
        rows,parts=report(w,m['model'],a.names,'heldout')
        write_csv(out/'points.csv',rows);write_csv(out/'bands.csv',parts)
        publish(out/'identity.json',json.dumps(dict(frozen=sha(a.frozen/'frozen.json'),receipts={n:sha(w/n/'identity.json') for n in a.names}),indent=2)+'\n')
    else:
        from ts_wire_replay import build_probe,run_case
        model=json.loads((a.frozen/'frozen.json').read_text());gt=a.gate/'table.txt';sf=a.frozen/'table.txt'
        if prior['table']!=sha(gt) or model['table']!=sha(sf) or model['gate']!=sha(a.gate/'frozen.json'):raise ValueError('wrong ternary codebooks')
        os.environ.update(HHI_R62_TABLE=str(gt.resolve()),HHI_R64_TABLE=str(sf.resolve()))
        if not (w/'DecoderApp').exists():build_probe(a.build.resolve(),w,ordinary='ternary_skip')
        rows=[]
        for n in a.names:rows+=run_case(w,out,folder(n),None,policies=(0,4,8,12),profile='ternary_skip')
        write_csv(out/'wire.csv',rows);publish(out/'identity.json',json.dumps(dict(frozen=sha(sf),gate=sha(gt),probe=sha(w/'DecoderApp'),streams={n:sha(w/n/'wire_m0.bin') for n in a.names}),indent=2)+'\n')


if __name__=='__main__':main()
