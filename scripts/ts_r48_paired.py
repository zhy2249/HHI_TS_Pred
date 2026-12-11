#!/usr/bin/env python3
"""Measure conditional odds of real signed-amplitude decisions using paired per-sample native losses."""
import argparse
import csv
import json
import subprocess
from pathlib import Path

import numpy as np
from check_bugfix_anchor import check_log
from ts_grid_fit import TRAIN,native_table,penalty
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r46_boundary import build_decoder
from ts_support_fit import charge,odds_rows

FEATURES=('relative','scaled','paired','joint')
SHIFTS=np.arange(-255,256);FEE=np.array([penalty(i) for i in range(-510,511)])


def collect(work,name):
    _,run=read_arm(folder(name),'reference');dest=work/name;dest.mkdir(exist_ok=True)
    rec=dest/'identity.json';file=dest/'observed.npz'
    if rec.exists():
        meta=json.loads(rec.read_text())
        if meta['stream']!=sha(run/'stream.bin') or meta['decoder']!=sha(work/'DecoderApp') or meta['observed']!=sha(file):raise ValueError('wrong paired data')
        return
    with (dest/'decode.log').open('w') as o:
        result=subprocess.run([str(work/'DecoderApp'),'-b',str(run/'stream.bin')],stdout=o,stderr=subprocess.PIPE,text=True,check=True)
    native,rd=check_log(run/'encode.log',32,False,False)
    if native!=check_log(dest/'decode.log',32,True,True)[0]:raise ValueError('original sign reconstruction mismatch')
    rows=[];pic=[];samples=[]
    for line in result.stderr.splitlines():
        if line.startswith('R48_H '):rows.append(list(map(int,line[6:].split())))
        if line.startswith('R48_P '):
            poc,f,r,n,o,cost,reorder,tie=map(int,line[6:].split())
            pic.append(dict(poc=poc,family=f,remaining_class=r,bins=n,ones=o,native=cost,reordered=reorder,tied=tie))
        if line.startswith('R48_V '):samples.append(line[6:])
    raw=np.array(rows,dtype=np.int64);prices=native_table()
    truth=list(csv.DictReader((ROOT/'runs/ts_r45/counts'/name/'pictures.csv').open()))
    for a in (0,1):
        items=[x for x in truth if (int(x['poc'])!=0)==bool(a)]
        n,o,cost=(sum(int(x[k]) for x in items) for k in ('bins','ones','native_frac'))
        for feature in range(4):
            sub=raw[(raw[:,0]==a)&(raw[:,3]==feature)]
            if (int(sub[:,6:].sum()),int(sub[:,7].sum()),int((sub[:,6:]*prices[sub[:,5]]).sum()))!=(n,o,cost):
                raise ValueError('incomplete paired histogram')
    np.savez_compressed(file,rows=raw);write_csv(dest/'pictures.csv',pic)
    state=dest/'states.txt';publish(state,'\n'.join(samples)+'\n')
    checked=subprocess.check_output(['lake','env','lean','--run','CheckPairedMargin.lean',str(state)],cwd=ROOT/'lean',text=True).strip()
    publish(rec,json.dumps(dict(name=name,decoder=sha(work/'DecoderApp'),stream=sha(run/'stream.bin'),observed=sha(file),
        picture=sha(dest/'pictures.csv'),bits=[int(x[0]) for x in rd.values()],lean=checked,md5=len(native)),indent=2)+'\n')


def load(w,name):
    p=w/name;m=json.loads((p/'identity.json').read_text())
    if m['observed']!=sha(p/'observed.npz') or m['picture']!=sha(p/'pictures.csv'):raise ValueError('stale sign margins')
    return np.load(p/'observed.npz')['rows'],np.array(m['bits'])


def hists(rows,feature,first=0):
    h=np.zeros((8,3,16,512,2),dtype=np.int64)
    sub=rows[(rows[:,3]==feature)&(rows[:,0]>=first)]
    np.add.at(h,(sub[:,1],sub[:,2],sub[:,4],sub[:,5]),sub[:,6:])
    return h


def select(cost,prior):
    # Exact minimum over non-increasing integer odds multipliers on this ordered feature.
    score=cost+FEE[SHIFTS[None,:]-np.asarray(prior)[:,None]+510]
    tail=np.zeros(511,dtype=np.int64);back=[]
    for row in score[::-1]:
        v=row+tail;best=np.minimum.accumulate(v)
        back.append(np.maximum.accumulate(np.where(np.r_[True,best[1:]<best[:-1]],np.arange(511),0)));tail=best
    result=[];cap=510
    for vec in back[::-1]:cap=int(vec[cap]);result.append(cap-255)
    return np.array(result)


def fit(cost,which):
    groups=[list(range(16))] if which!=3 else [list(range(j,16,4)) for j in range(4)]
    out=np.zeros((8,3,16),dtype=int)
    for f in range(8):
        for ix in groups:
            parent=select(cost[f].sum(axis=0)[ix],np.zeros(len(ix),dtype=int))
            for rem in range(3):out[f,rem,ix]=select(cost[f,rem,ix],parent)
    return out.tolist()


def report(w,names,models,role):
    table=native_table();grid=odds_rows();rows=[]
    for n in names:
        raw,b=load(w,n)
        for fi,feature in enumerate(FEATURES):
            vals=np.asarray(models[feature]);idx=grid[vals+255]
            for start in (0,1):
                h=hists(raw,fi,start);cost=(h*(table[idx]-table)).sum(axis=(1,2,3,4))
                for scope,ix in [('all',list(range(8))),('Y',list(range(4))),('CbCr',list(range(4,8)))]:
                    val=int(cost[ix].sum());den=int(b[start:].sum())
                    rows.append(dict(name=n,role=role,feature=feature,first_poc=start,scope=scope,events=int(h[ix].sum()),
                        native=int((h[ix]*table).sum()),frac_delta=val,anchor_bits=den,conditional_J_pct=100*val/32768/den))
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['collect','train','test'])
    p.add_argument('names',nargs='*');p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path)
    p.add_argument('--frozen',type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    if a.action=='collect':
        if not (w/'DecoderApp').exists():build_decoder(a.build.resolve(),w,['TS_R48_PAIRED'])
        for n in a.names:collect(w,n)
        return
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.action=='train':
        names=TRAIN;raw={n:load(w,n)[0] for n in names};prices=native_table();grid=odds_rows()
        models={};held={n:{} for n in names}
        for fi,feature in enumerate(FEATURES):
            values={n:charge(hists(r,fi),prices,grid) for n,r in raw.items()};total=sum(values.values())
            models[feature]=fit(total,fi)
            for n in names:held[n][feature]=fit(total-values[n],fi)
        path=out/'frozen.json';publish(path,json.dumps(models,separators=(',',':'))+'\n')
        rows=report(w,names,models,'development')
        for n in names:rows.extend(report(w,[n],held[n],'leave_one_out'))
    else:
        names=a.names;path=a.frozen;rows=report(w,names,json.loads(path.read_text()),'heldout')
    write_csv(out/'points.csv',rows)
    publish(out/'identity.json',json.dumps(dict(frozen=sha(path),inputs={n:sha(w/n/'identity.json') for n in names}),indent=2)+'\n')


if __name__=='__main__':main()
