#!/usr/bin/env python3
"""Measure and recode native residual-presence gates with prior reconstructed coefficient support."""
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
from ts_r46_boundary import replace
from ts_r48_paired import FEE,select
from ts_r61_reference import instrument as amplitude,build
from ts_support_fit import charge,odds_rows


def instrument(name,src,wire=False):
    defines='#define TS_R62 1\n'
    inc=f'#include "{ROOT}/scripts/ts_r62_zero.h"\n'
    if wire:inc=f'#include "{ROOT}/scripts/ts_wire_trace.h"\n'+inc
    if name=='CABACReader':
        src=amplitude(name,src)
        k="  TsR61::observed.begin(cs);"
        src=replace(src,k,k+"\n#ifdef TS_R63\n  TsR62::observed.nextPicture();\n#endif\n#ifdef TS_R64\n  TsR64::observed.begin();\n#endif\n#ifdef TS_R74_AUDIT\n  TsR74::audit.begin();\n#endif")
        k='void CABACReader::coding_tree_unit(';src=replace(src,k,inc+k)
        for call,area,f in [('Ctx::SkipFlag(ctxId)','cu.Y()','0'),('Ctx::QtRootCbf()','cu.Y()','1')]:
            expected=2 if f=='0' else 1
            k=f'm_binDecoder.decodeBin({call})'
            if src.count(k)!=expected:raise ValueError('native gate coverage moved')
            src=src.replace(k,f'TsR62::observed.read(m_binDecoder,{area},{call},{f})')
        k='const bool cbf = m_binDecoder.decodeBin(ctxSet(ctxId))'
        src=replace(src,k,'const bool cbf = TsR62::observed.read(m_binDecoder,area,ctxSet(ctxId),2+int(area.compID))')
    else:
        k='void BinDecoderBase::start()\n{';src=replace(src,k,inc+k)
        k='  TsWire::trace.regular(' if wire else '  if (tsAudit) { tsAudit->bin('
        src=replace(src,k,'  TsR62::observed.native(ctxId,probModel,bin);\n'+k)
    return defines+src


def collect(w,n):
    _,ref=read_arm(folder(n),'reference');d=w/n;d.mkdir(exist_ok=True);rec=d/'identity.json';file=d/'hist.npz'
    stream=sha(ref/'stream.bin');decoder=sha(w/'DecoderApp')
    if rec.exists():
        m=json.loads(rec.read_text())
        if (m['stream'],m['decoder'],m['hist'])!=(stream,decoder,sha(file)):raise ValueError('stale gate collection')
        return
    log=d/'decode.log'
    with log.open('w') as dst:
        rr=subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],stdout=dst,stderr=subprocess.PIPE,check=True,text=True)
    md,rd=check_log(ref/'encode.log',32,False,False)
    if md!=check_log(log,32,True,True)[0]:raise ValueError('changed native reconstruction')
    hist=np.zeros((2,5,6,512,2),dtype=np.int64);pics=[];samples=[];prices=native_table()
    for ln in rr.stderr.splitlines():
        if ln.startswith('R62_H '):
            i,f,k,j,z,b=map(int,ln.split()[1:]);hist[i,f,k,j]=z,b
        elif ln.startswith('R62_P '):
            i,f,k,num,ones,cost=map(int,ln.split()[1:])
            pics.append(dict(poc=i,family=f,band=k,bins=num,ones=ones,native_frac=cost))
        elif ln.startswith('R62_V '):samples.append(ln[6:])
    if set(rd)!=set(range(32)) or hist[0,:,:5].any():raise ValueError('noncausal or incomplete gate panel')
    for period in range(2):
        for f in range(5):
            for k in range(6):
                sel=[v for v in pics if bool(v['poc'])==bool(period) and v['family']==f and v['band']==k];h=hist[period,f,k]
                if [int(h.sum()),int(h[:,1].sum()),int((h*prices).sum())]!=[sum(v[key] for v in sel) for key in ('bins','ones','native_frac')]:
                    raise ValueError('gate fractional price mismatch')
    np.savez_compressed(file,hist=hist);write_csv(d/'pictures.csv',pics);witness=d/'witness.txt';publish(witness,'\n'.join(samples)+'\n')
    proof=subprocess.check_output(['lake','env','lean','--run','CheckTemporalZero.lean',str(witness)],cwd=ROOT/'lean',text=True).strip()
    publish(rec,json.dumps(dict(name=n,stream=stream,decoder=decoder,hist=sha(file),picture=sha(d/'pictures.csv'),lean=proof,
        bits=[int(x[0]) for x in rd.values()],md5=len(md),trace=hashlib.sha256(rr.stderr.encode()).hexdigest()),indent=2)+'\n')


def load(w,n):
    d=w/n;m=json.loads((d/'identity.json').read_text());file=d/'hist.npz'
    if sha(file)!=m['hist'] or sha(d/'pictures.csv')!=m['picture']:raise ValueError('changed gate sample')
    return np.load(file)['hist'],m


def fit(h):
    costs=charge(h.sum(axis=0)[:,:5],native_table(),odds_rows());common=[];split=[]
    for f,c in enumerate(costs):
        pooled=c.sum(axis=0)+FEE[255:766]
        j=min(range(511),key=lambda k:(int(pooled[k]),abs(k-255),k));fixed=j-255
        parent=np.full(5,fixed,dtype=int);common.append(parent.tolist())
        x=select(c,parent) if f==0 else select(c[::-1],parent)[::-1]
        delta=sum(int(c[k,x[k]+255])-int(c[k,j])+int(FEE[510+x[k]-fixed]) for k in range(5))
        split.append(x.tolist() if delta<0 else parent.tolist())
    return dict(pooled=common,support=split)


def report(w,names,models,role):
    rows=[];branches=[];g=odds_rows();prices=native_table()
    for n in names:
        h,m=load(w,n)
        for mode,table in models.items():
            d=np.asarray(table);diff=prices[g[d+255]]-prices
            for start in (0,1):
                total=h[start:].sum(axis=0);cur=total[:,:5];den=sum(m['bits'][start:])
                costs=(cur*diff).sum(axis=(2,3))
                for f in range(5):
                    for k in range(5):
                        hh=cur[f,k];branches.append(dict(name=n,role=role,mode=mode,first_poc=start,family=f,band=k,
                            bins=int(hh.sum()),ones=int(hh[:,1].sum()),native_frac=int((hh*prices).sum()),delta_frac=int(costs[f,k]),shift=int(d[f,k])))
                for label,sl in [('all',slice(None)),('CBF',slice(1,None)),('skip',slice(0,1))]:
                    val=int(costs[sl].sum());rows.append(dict(name=n,role=role,mode=mode,first_poc=start,scope=label,
                        eligible=int(cur[sl].sum()),all_events=int(total[sl].sum()),delta_frac=val,anchor_bits=den,J_pct=100*val/32768/den))
    return rows,branches


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('collect','fit','score','wire'));p.add_argument('names',nargs='*')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--frozen',type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=(a.out or w).resolve();out.mkdir(parents=True,exist_ok=True)
    if a.action=='collect':
        if not (w/'DecoderApp').exists():build(a.build.resolve(),w,instrument)
        for n in a.names:collect(w,n)
    elif a.action=='fit':
        hs={n:load(w,n)[0] for n in TRAIN};model=fit(sum(hs.values()))
        pf=out/'table.txt';publish(pf,'\n'.join(' '.join(map(str,row)) for row in model['support'])+'\n')
        publish(out/'frozen.json',json.dumps(dict(model=model,training=list(TRAIN),receipts={n:sha(w/n/'identity.json') for n in TRAIN},table=sha(pf)),indent=2)+'\n')
        rows,ds=report(w,TRAIN,model,'development')
        for n in TRAIN:
            r,s=report(w,[n],fit(sum(h for k,h in hs.items() if k!=n)),'leave_one_out');rows+=r;ds+=s
        write_csv(out/'points.csv',rows);write_csv(out/'branches.csv',ds)
    elif a.action=='score':
        frozen=a.frozen/'frozen.json';m=json.loads(frozen.read_text())
        if set(a.names)&set(m['training']):raise ValueError('dependent evaluation')
        rows,ds=report(w,a.names,m['model'],'heldout')
        write_csv(out/'points.csv',rows);write_csv(out/'branches.csv',ds)
        publish(out/'identity.json',json.dumps(dict(frozen=sha(frozen),receipts={n:sha(w/n/'identity.json') for n in a.names}),indent=2)+'\n')
    else:
        from ts_wire_replay import build_probe,run_case
        m=json.loads((a.frozen/'frozen.json').read_text());pf=a.frozen/'table.txt'
        if sha(pf)!=m['table']:raise ValueError('incorrect temporal gate table')
        os.environ['HHI_R62_TABLE']=str(pf.resolve())
        if not (w/'DecoderApp').exists():build_probe(a.build.resolve(),w,ordinary='zero_reference')
        rows=[]
        for n in a.names:rows+=run_case(w,out,folder(n),None,policies=(0,4,8,12),profile='zero_reference')
        write_csv(out/'wire.csv',rows)
        publish(out/'identity.json',json.dumps(dict(frozen=sha(pf),probe=sha(w/'DecoderApp'),streams={n:sha(w/n/'wire_m0.bin') for n in a.names}),indent=2)+'\n')


if __name__=='__main__':main()
