#!/usr/bin/env python3
"""Calibrate a single all-zero continuation atom using actual counterfactual DQ and native probability paths."""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
from check_bugfix_anchor import check_log
from ts_grid_fit import TRAIN,native_table,penalty
from ts_r20_group_replay import ROOT,build_reader
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder

GRID=np.arange(-255,256,dtype=np.int64)


def instrument(src):
    a=src.index('void CABACReader::residual_coding_coef(');f=src.index('void CABACReader::residual_coding_subblock(');e=src.index('\n}\n',f)
    h,b=src[a:f],src[f:e]
    key='  cctx.setScanPosLast(tu.lastPos[compID]);';assert h.count(key)==1;h=h.replace(key,key+'\n  TsR50::corpus.poc=tu.cu->slice->m_poc;')
    key='  const int  minSubPos     = cctx.minSubPos();';assert b.count(key)==1;b=b.replace(key,'  TsR50::Tail r50;\n'+key)
    key='m_binDecoder.decodeBin(sigCtxId)';assert b.count(key)==1;b=b.replace(key,'r50.read(m_binDecoder,sigCtxId,state)')
    key='    state = int((stateTransTable >> ((state << 3) + ((coeff[blkPos] & 1) << 2))) & 15);';assert b.count(key)==1
    b=b.replace(key,key+'\n    if(sigFlag && numNonZero==1)r50.first(cctx,coeff,nextSigPos-1,remRegBins,state,stateTransTable,getCtx(),coeff[blkPos]);')
    return src[:a]+f'#include "{ROOT}/scripts/ts_r50_tail.h"\n'+h+b+src[e:]


def collect(w,n):
    _,ref=read_arm(folder(n),'reference');d=w/n;d.mkdir(exist_ok=True);fp=d/'observed.npz';ip=d/'identity.json'
    if ip.exists():
        m=json.loads(ip.read_text())
        if sha(fp)!=m['observed'] or sha(w/'DecoderApp')!=m['decoder'] or sha(ref/'stream.bin')!=m['reference']:raise ValueError('stale suffix corpus')
        return
    with (d/'decode.log').open('w') as o:
        rr=subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],stdout=o,stderr=subprocess.PIPE,text=True,check=True)
    md,rd=check_log(ref/'encode.log',32,False,False)
    if md!=check_log(d/'decode.log',32,True,True)[0]:raise ValueError('native suffix control stream')
    es=[];xs=[];ps=[];vs=[]
    for l in rr.stderr.splitlines():
        if l.startswith('R50_E '):es.append(list(map(int,l[6:].split())))
        if l.startswith('R50_H '):xs.append(list(map(int,l[6:].split())))
        if l.startswith('R50_P '):ps.append(list(map(int,l[6:].split())))
        if l.startswith('R50_V '):vs.append(l[6:])
    events=np.asarray(es,dtype=np.int64);data=np.asarray(xs,dtype=np.int64);pics=np.asarray(ps,dtype=np.int64);rates=native_table()
    if int((rates[data[:,3]]*data[:,5:]).sum())!=pics[:,3].sum() or data[:,5:].sum()!=pics[:,2].sum() or events[:,4:].sum()!=pics[:,4].sum() or events[:,5].sum()!=pics[:,5].sum():
        raise ValueError('raw and visited counterfactual populations differ')
    np.savez_compressed(fp,events=events,data=data,pictures=pics)
    sp=d/'states.txt';publish(sp,'\n'.join(vs)+'\n')
    lean=subprocess.check_output(['lake','env','lean','--run','CheckEmptySuffix.lean',str(sp)],cwd=ROOT/'lean',text=True).strip()
    publish(ip,json.dumps(dict(name=n,decoder=sha(w/'DecoderApp'),reference=sha(ref/'stream.bin'),observed=sha(fp),lean=lean,
        bits=[int(x[0]) for x in rd.values()],md5=len(md)),indent=2)+'\n')


def load(w,n):
    d=w/n;i=json.loads((d/'identity.json').read_text())
    if sha(d/'observed.npz')!=i['observed']:raise ValueError('suffix inputs changed')
    raw=np.load(d/'observed.npz')
    return raw['events'],raw['data'],np.array(i['bits'])


def costs(events):
    out=np.zeros((12,4,len(GRID)));k=(256+GRID)/(256-GRID)
    for f in range(12):
        for t in range(4):
            s=events[(events[:,1]==f)&(events[:,2]==t)]
            if not len(s):continue
            hist=np.bincount(s[:,3],s[:,4]+s[:,5],minlength=32769);z=np.flatnonzero(hist)
            # Ideal normalized likelihood for this atom. Rounded prefix prices are checked independently.
            for a in range(0,len(z),512):
                indices=z[a:a+512];out[f,t]+=(np.log2(1+(k[:,None]-1)*indices[None,:]/32768)*hist[indices]).sum(axis=1)
            out[f,t]-=int(s[:,5].sum())*np.log2(k)
    return out


def pick(v,parent):
    scores=v+np.array([penalty(int(x)-parent)/32768 for x in GRID])
    return int(GRID[min(np.flatnonzero(scores==scores.min()),key=lambda i:(abs(int(GRID[i])-parent),int(GRID[i])))])


def fit(v):
    base=pick(v.sum(axis=(0,1)),0);family=np.zeros((12,4),dtype=int);full=family.copy()
    for f in range(12):
        d=pick(v[f].sum(axis=0),base);family[f]=d
        for t in range(4):full[f,t]=pick(v[f,t],d)
    return dict(global_atom=np.full((12,4),base).tolist(),family=family.tolist(),length=full.tolist())


def report(w,names,tables,role):
    rates=native_table();out=[]
    for name in names:
        es,x,b=load(w,name)
        for mode,tab in tables.items():
            ds=np.array(tab)
            for start in (0,1):
                e=es[es[:,0]>=start];r=x[x[:,0]>=start];bits=int(b[start:].sum())
                h=ds[r[:,1],r[:,2]];raw=64*r[:,3]+32;z=r[:,4]
                den=(256-h)*(32768-z)+(256+h)*z
                j=np.clip((raw*(256-h)*32768+den//2)//den,1,32767)>>6
                actual=((rates[j]-rates[r[:,3]])*r[:,5:]).sum(axis=1)
                k=(256+ds[e[:,1],e[:,2]])/(256-ds[e[:,1],e[:,2]])
                ideal=(e[:,4]+e[:,5])*np.log2(1+(k-1)*e[:,3]/32768)-e[:,5]*np.log2(k)
                for c in (-1,0,1):
                    a=r[:,1]//6==c if c>=0 else np.ones(len(r),dtype=bool);ee=e[:,1]//6==c if c>=0 else np.ones(len(e),dtype=bool)
                    v=int(actual[a].sum())
                    out.append(dict(name=name,role=role,mode=mode,first_poc=start,channel=c,offered=int(r[a,5:].sum()),groups=int(e[ee,4:].sum()),
                        empty=int(e[ee,5].sum()),predicted_empty=float(((e[ee,4]+e[ee,5])*e[ee,3]/32768).sum()),
                        ideal_atom_bits=float(ideal[ee].sum()),native_delta_frac=v,picture_bits=bits,J_pct=100*v/32768/bits))
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['collect','train','test']);p.add_argument('names',nargs='*')
    p.add_argument('--work',required=True,type=Path);p.add_argument('--out',type=Path);p.add_argument('--frozen',type=Path)
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    if a.action=='collect':
        if not (w/'DecoderApp').exists():build_reader(instrument((ROOT/'source/Lib/DecoderLib/CABACReader.cpp').read_text()),a.build.resolve(),w)
        for n in a.names:collect(w,n)
        return
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.action=='train':
        names=TRAIN;cs={n:costs(load(w,n)[0]) for n in names};v=sum(cs.values());models=fit(v);path=out/'frozen.json'
        publish(path,json.dumps(models,separators=(',',':'))+'\n');rows=report(w,names,models,'development')
        for n in names:rows.extend(report(w,[n],fit(v-cs[n]),'leave_one_out'))
    else:
        names=a.names;path=a.frozen;rows=report(w,names,json.loads(path.read_text()),'heldout')
    write_csv(out/'points.csv',rows);publish(out/'identity.json',json.dumps(dict(inputs={n:sha(w/n/'identity.json') for n in names},frozen=sha(path)),indent=2)+'\n')


if __name__=='__main__':main()
