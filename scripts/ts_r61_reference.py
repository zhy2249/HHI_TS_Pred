#!/usr/bin/env python3
"""Test temporal quantized-magnitude evidence given the actual residual CABAC probability."""
import argparse
import csv
import hashlib
import json
import os
import shlex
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
from ts_r48_paired import select,FEE
from ts_support_fit import charge,odds_rows
from ts_temporal_probe_source import current_cpp

FAMILIES=18


def instrument(name,src,wire=False):
    inc=f'#include "{ROOT}/scripts/ts_r61_reference.h"\n'
    if wire:
        inc=f'#include "{ROOT}/scripts/ts_wire_trace.h"\n'+inc
    if name=='CABACReader':
        key='void CABACReader::coding_tree_unit('
        src=replace(src,key,inc+key)
        key='  PROFILER_SCOPE(1, g_timeProfiler, P_PARSE_CTU);'
        src=replace(src,key,key+'\n  TsR61::observed.begin(cs);')
        start=src.index('void CABACReader::residual_coding_coef(')
        end=src.index('\n}\n',start)
        key='  if (tu.mtsIdx[compID] == MtsType::SKIP'
        return src[:start]+replace(src[start:end],key,'  TsR61::Scope temporalAmplitude(tu,compID);\n'+key)+src[end:]
    key='void BinDecoderBase::start()\n{'
    src=replace(src,key,inc+key)
    key='  TsWire::trace.regular(' if wire else '  if (tsAudit) { tsAudit->bin('
    return replace(src,key,'  TsR61::observed.event(ctxId,probModel,bin);\n'+key)


def build(build_dir,work,adapt=instrument):
    lib=ROOT/'source/Lib/DecoderLib'
    flags=(build_dir/'source/Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()
    cc=['c++']
    for key in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
        cc+=shlex.split(next(line.split('=',1)[1] for line in flags if line.startswith(key+' =')))
    objects=[]
    for name in ('CABACReader','BinDecoder'):
        src=work/(name+'.cpp');src.write_text(adapt(name,current_cpp((lib/(name+'.cpp')).read_text())))
        obj=work/(name+'.o')
        subprocess.run([*cc,'-I',str(lib),'-c',str(src),'-o',str(obj)],cwd=build_dir,check=True)
        objects.append(str(obj))
    app=build_dir/'source/App/DecoderApp'
    link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    i=link.index('-o');link[i+1]=str(work/'DecoderApp');link[i:i]=objects
    subprocess.run(link,cwd=app,check=True)


def collect(w,n):
    _,arm=read_arm(folder(n),'reference');d=w/n;d.mkdir(exist_ok=True)
    f=d/'observed.npz';out=d/'identity.json';stream=sha(arm/'stream.bin');program=sha(w/'DecoderApp')
    if out.exists():
        m=json.loads(out.read_text())
        if (m['stream'],m['decoder'],m['hist'])!=(stream,program,sha(f)):raise ValueError('different temporal snapshot')
        return
    with (d/'decode.log').open('w') as log:
        rr=subprocess.run([str(w/'DecoderApp'),'-b',str(arm/'stream.bin')],stdout=log,stderr=subprocess.PIPE,text=True,check=True)
    md,rd=check_log(arm/'encode.log',32,False,False)
    if md!=check_log(d/'decode.log',32,True,True)[0]:raise ValueError('changed anchor reconstruction')
    hist=np.zeros((2,FAMILIES,4,512,2),dtype=np.int64);pictures={};samples=[]
    previous={};current={};poc=-1;classes={};blocks=0
    for line in rr.stderr.splitlines():
        if not line.startswith('R61_'):continue
        tag,*items=line.split()
        if tag=='R61_V':samples.append(line[6:]);continue
        v=list(map(int,items))
        if tag=='R61_H':
            period,fam,cls,j,z,o=v;hist[period,fam,cls,j]=z,o
        elif tag=='R61_P':
            i,fam,num,ones,cost=v;pictures[i,fam]=[num,ones,cost]
        elif tag=='R61_B':
            i,c,stride,height,x0,y0,x1,y1,peak,cond,z,u,b,valid=v
            if i!=poc:
                previous,current=(current if i==poc+1 else {}),{};poc=i
            if c not in current:current[c]=np.zeros((height,stride),dtype=np.uint8)
            region=(slice(y0,y1),slice(x0,x1));target=current[c][region]
            if cond<3:
                src=previous.get(c)
                values=src[region].ravel() if src is not None else np.zeros(target.size,dtype=np.uint8)
                counts=np.bincount(values,minlength=3).tolist()
                med=int(np.searchsorted(np.cumsum(counts),(len(values)+1)//2))
                if (z,u,b)!=tuple(counts) or med!=cond or not valid:raise ValueError('replayed grid differs from native causal entries')
            elif any((z,u,b)) or (valid and target.size):raise ValueError('invalid unobserved grid')
            if np.any(target) or peak>2:raise ValueError('overlapping coded TU or invalid level')
            target.fill(peak);key=(i,c,cond,peak);classes[key]=classes.get(key,0)+1;blocks+=1
    prior=ROOT/'runs/ts_r42/counts'/n
    rm=json.loads((prior/'identity.json').read_text())
    if rm['stream']!=stream or rm['pictures']!=sha(prior/'pictures.csv'):raise ValueError('wrong independent reference')
    witness={(int(v['poc']),int(v['family'])):[int(v[k]) for k in ('bins','ones','native_frac')] for v in csv.DictReader((prior/'pictures.csv').open())}
    if pictures!=witness:raise ValueError('temporal census differs from independent native events')
    prices=native_table()
    for period in range(2):
        for fam in range(FAMILIES):
            rows=[v for (i,j),v in pictures.items() if j==fam and bool(i)==bool(period)]
            h=hist[period,fam]
            if [int(h.sum()),int(h[...,1].sum()),int((h*prices).sum())]!=[sum(v[k] for v in rows) for k in range(3)]:
                raise ValueError('temporal residual histogram does not account for every event')
    if hist[0,:,:3].any() or set(rd)!=set(range(32)):raise ValueError('probability reads an unavailable previous picture')
    state=d/'states.txt';publish(state,'\n'.join(samples)+'\n')
    proof=subprocess.check_output(['lake','env','lean','--run','CheckTemporalAmplitude.lean',str(state)],cwd=ROOT/'lean',text=True).strip()
    np.savez_compressed(f,hist=hist)
    write_csv(d/'classes.csv',[dict(poc=i,component=c,previous=k,current=v,tus=cnt) for (i,c,k,v),cnt in sorted(classes.items())])
    publish(out,json.dumps(dict(name=n,stream=stream,decoder=program,hist=sha(f),classes=sha(d/'classes.csv'),md5=len(md),blocks=blocks,
        lean=proof,bits=[int(row[0]) for row in rd.values()],native=sha(prior/'identity.json'),trace=hashlib.sha256(rr.stderr.encode()).hexdigest()),indent=2)+'\n')


def load(w,n):
    d=w/n;m=json.loads((d/'identity.json').read_text());f=d/'observed.npz'
    if m['hist']!=sha(f):raise ValueError('different 32-frame J observations')
    return np.load(f)['hist'],m


def fit(h):
    costs=charge(h.sum(axis=0)[:,:3],native_table(),odds_rows())
    shared=[];temporal=[]
    for f,items in enumerate(costs):
        if f in (2,5):
            shared.append([0]*3);temporal.append([0]*3);continue
        pooled=items.sum(axis=0)+FEE[255:766]
        j=min(range(511),key=lambda i:(int(pooled[i]),abs(i-255),i))
        fixed=j-255;shared.append([fixed]*3)
        # The previous class is ordered low to high; select() uses descending odds.
        v=select(items[::-1],np.full(3,fixed,dtype=int))[::-1]
        cost=sum(int(items[k,v[k]+255])+int(FEE[v[k]-fixed+510]) for k in range(3))
        base=int(items[:,j].sum())
        temporal.append(v.tolist() if cost<base else [fixed]*3)
    return dict(pooled=shared,temporal=temporal)


def report(w,model,names,role):
    rows=[];details=[];prices=native_table();grid=odds_rows()
    for n in names:
        h,m=load(w,n)
        for name,table in model.items():
            d=np.asarray(table);diff=prices[grid[d+255]]-prices
            for start in (0,1):
                cur=h[start:].sum(axis=0)[:,:3]
                cost=(cur*diff).sum(axis=(2,3));bits=sum(m['bits'][start:])
                for fam in range(FAMILIES):
                    for k in range(3):
                        hh=cur[fam,k];cnt=int(hh.sum());ones=int(hh[:,1].sum())
                        details.append(dict(name=n,role=role,model=name,first_poc=start,family=fam,prior=k,events=cnt,ones=ones,
                            native_frac=int((hh*prices).sum()),change_frac=int(cost[fam,k]),shift=int(d[fam,k])))
                for scope,sl in [('all',slice(None)),('TS',slice(0,6)),('ordinary',slice(6,None))]:
                    hh=cur[sl];delta=int(cost[sl].sum());tot=h[start:,sl].sum()
                    rows.append(dict(name=n,role=role,model=name,first_poc=start,scope=scope,eligible=int(hh.sum()),all_events=int(tot),
                        native_frac=int((hh*prices).sum()),delta_frac=delta,anchor_bits=bits,J_pct=100*delta/(32768*bits)))
    return rows,details


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('collect','fit','score','wire'));p.add_argument('names',nargs='*')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--frozen',type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=(a.out or w).resolve();out.mkdir(parents=True,exist_ok=True)
    if a.action=='collect':
        if not (w/'DecoderApp').exists():build(a.build.resolve(),w)
        for n in a.names:collect(w,n)
    elif a.action=='fit':
        hs={n:load(w,n)[0] for n in TRAIN};model=fit(sum(hs.values()))
        pf=out/'table.txt';publish(pf,'\n'.join(' '.join(map(str,row)) for row in model['temporal'])+'\n')
        publish(out/'frozen.json',json.dumps(dict(model=model,training=list(TRAIN),receipts={n:sha(w/n/'identity.json') for n in TRAIN},table=sha(pf)),indent=2)+'\n')
        rows,ds=report(w,model,TRAIN,'development')
        for n in TRAIN:
            loo=fit(sum(h for k,h in hs.items() if k!=n))
            r,detail=report(w,loo,[n],'leave_one_out');rows+=r;ds+=detail
        write_csv(out/'points.csv',rows);write_csv(out/'families.csv',ds)
    elif a.action=='score':
        frozen=a.frozen/'frozen.json';m=json.loads(frozen.read_text())
        if set(a.names)&set(m['training']):raise ValueError('development set in independent report')
        rows,ds=report(w,m['model'],a.names,'heldout')
        write_csv(out/'points.csv',rows);write_csv(out/'families.csv',ds)
        publish(out/'identity.json',json.dumps(dict(frozen=sha(frozen),samples={n:sha(w/n/'identity.json') for n in a.names}),indent=2)+'\n')
    else:
        from ts_wire_replay import build_probe,run_case
        m=json.loads((a.frozen/'frozen.json').read_text());pf=a.frozen/'table.txt'
        if sha(pf)!=m['table']:raise ValueError('different temporal table')
        os.environ['HHI_R61_TABLE']=str(pf.resolve())
        if not (w/'DecoderApp').exists():build_probe(a.build.resolve(),w,ordinary='temporal')
        rows=[]
        for n in a.names:rows+=run_case(w,out,folder(n),None,policies=(0,4,8,12),profile='temporal')
        write_csv(out/'wire.csv',rows)
        publish(out/'identity.json',json.dumps(dict(frozen=sha(pf),probe=sha(w/'DecoderApp'),streams={n:sha(w/n/'wire_m0.bin') for n in a.names}),indent=2)+'\n')


if __name__=='__main__':main()
