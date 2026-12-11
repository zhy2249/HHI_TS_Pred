#!/usr/bin/env python3
"""Replay the actual TS inverse rank and native nomination predicate across the legacy build switch."""
import argparse
import collections
import json
import os
import shlex
import struct
import subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder

EVENT=struct.Struct('=13i')


def patch(src):
    k='#include "CABACReader.h"'
    if src.count(k)!=1:raise ValueError('missing actual reader')
    src=src.replace(k,k+f'\n#include "{ROOT}/scripts/ts_r77_native_gate.h"')
    k='void CABACReader::residual_codingTS(TransformUnit &tu, CompID compID)\n{'
    if src.count(k)!=1:raise ValueError('missing TS block selector')
    src=src.replace(k,k+'\n  TsR77::observed.begin(tu,compID);')
    k='tcoeff = cctx.decDeriveModCoeff(rightPixel, belowPixel, tcoeff, prediction, protect);'
    if src.count(k)!=1:raise ValueError('unexpected third-pass reader layout')
    return src.replace(k,'tcoeff = TsR77::observed.inverse(cctx,rightPixel,belowPixel,tcoeff,prediction,protect,scanPos);')


def build(source,base,w,patch_reader=patch):
    w.mkdir(parents=True,exist_ok=True);lib=source/'source/Lib/DecoderLib';file=w/'CABACReader.cpp';file.write_text(patch_reader((lib/'CABACReader.cpp').read_text()))
    flags=(base/'source/Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines();cc=['c++']
    for key in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
        for v in shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(key+' ='))):
            # The current tree's include aliases are used by the older registered R72 build.
            if str(ROOT/'source/') in v:v=v.replace(str(ROOT/'source/'),str(source/'source/'))
            cc.append(v)
    obj=w/'Reader.o';subprocess.run([*cc,'-I',str(lib),'-c',str(file),'-o',str(obj)],cwd=base,check=True)
    app=base/'source/App/DecoderApp';link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=link.index('-o');link[i+1]=str(w/'DecoderApp');link.insert(i,str(obj));subprocess.run(link,cwd=app,check=True)


def invoke(exe,stream,log):
    r,w=os.pipe();env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))};env['HHI_R77_FD']=str(w)
    with log.open('wb') as f:p=subprocess.Popen([str(exe),'-b',str(stream)],stdout=f,stderr=subprocess.STDOUT,env=env,pass_fds=(w,))
    os.close(w);return p,os.fdopen(r,'rb')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--off',type=Path,default=ROOT/'runs/ts_r77/sealed_temporal_only')
    p.add_argument('--work',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    off=a.off.resolve();seal=json.loads((off/'ok.json').read_text())
    if seal['inputs']['revision']!='ea60e53919638d69e015811c2a4af618e0dccb41' or '-DJVET_BJUT_TS_FIXED_PREDICTOR=0' not in seal['inputs']['compiler_features']:
        raise ValueError('wrong independent build')
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    apps=[]
    for label,base in [('compiled_on',ROOT/'build/r72-native'),('compiled_out',off/'build')]:
        d=w/label
        if not (d/'DecoderApp').exists():build(off/'source-tree',base,d)
        apps.append(d/'DecoderApp')
    rows=[];ids=[]
    for n in a.names:
        m,b=read_arm(folder(n),'reference');frames=m['signature']['frames'];d=w/n;d.mkdir(exist_ok=True);active=[];samples=[];counts=collections.Counter();seen=collections.Counter()
        try:
            for i,e in enumerate(apps):active.append(invoke(e,b/'stream.bin',d/f'arm{i}.log'))
            while True:
                first=active[0][1].read(EVENT.size*512);second=active[1][1].read(EVENT.size*512)
                if first!=second or len(first)%EVENT.size:raise ValueError('legacy builds expose different real symbol/mapping sequences')
                if not first:break
                for poc,c,x,y,width,height,position,l,u,r,level,encoded,gate in EVENT.iter_unpack(first):
                    prior=max(abs(l),abs(u));band=0 if prior==0 else 1 if prior==1 else 2;relation=(level>prior)-(level<prior)
                    counts[c,band,relation,gate]+=1;key=c,band,relation,gate
                    if seen[key]<4:samples.append(' '.join(map(str,(l,u,r,level,encoded,gate))))
                    seen[key]+=1
            for proc,_ in active:
                if proc.wait(timeout=30):raise ValueError('actual decoder failed')
        finally:
            for proc,fp in active:
                fp.close()
                if proc.poll() is None:proc.terminate();proc.wait()
        native=check_log(b/'encode.log',frames,False,False)[0]
        for i in range(2):
            if check_log(d/f'arm{i}.log',frames,True,i==0)[0]!=native:raise ValueError('different output under legacy switch')
        for (c,band,rel,g),num in sorted(counts.items()):
            rows.append(dict(name=n,component=c,prior_band=band,level_vs_predictor=rel,native_upper_gate=g,observed_levels=num))
        f=d/'witness.txt';publish(f,'\n'.join(samples)+'\n')
        proof=(subprocess.check_output(['lake','env','lean','--run','CheckNativeMagnitudeGate.lean',str(f)],cwd=ROOT/'lean',text=True).strip()
               if samples else 'no applicable TS ranks observed')
        ids.append(dict(name=n,stream=sha(b/'stream.bin'),all_events=sum(counts.values()),decoders=list(map(sha,apps)),lean=proof,frames=frames,source=seal['inputs']['revision']))
    write_csv(out/'levels.csv',rows);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
