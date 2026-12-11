#!/usr/bin/env python3
"""Price and reconstruct all signed adjacent-level exchanges for the predeclared bounded native TU sample."""
import argparse
import csv
import gzip
import hashlib
import json
import os
import shlex
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r52_replay import build_probe as inverse_sources
from ts_r52_price import build_probe as price_sources
from ts_native_rd_reference import original


def build(base,w):
    wi=w/'inverse_sources';wp=w/'price_sources';wi.mkdir(exist_ok=True);wp.mkdir(exist_ok=True)
    inverse_sources(base,wi,True,True);price_sources(base,wp,True,True)
    objs=[]
    for name,lib,source in [('DecCu','DecoderLib',wi),('DecLib','DecoderLib',wi),('CABACReader','DecoderLib',wp),('TrQuant','CommonLib',wi)]:
        s=(source/(name+'.cpp')).read_text()
        if name=='DecLib':
            k='  TsR41Filter::finish(*m_pic);';assert s.count(k)==1;s=s.replace(k,'  // No candidate enters the reference during prefilter paired screening.')
        if name=='TrQuant':
            a=s.index('bool TrQuant::recCoeffSigns(');e=s.index('\n}\n',a);body=s[a:e];k='  return true;';assert body.count(k)==1
            body=body.replace(k,'  TsR52Price::corpus.score(tu,resCompID,m_tempCoeff,[&](){return prdCoeffSigns(tu,resCompID,fwdLUT);});\n'+k)
            s=s[:a]+f'#include "{ROOT}/scripts/ts_r52_price.h"\n'+body+s[e:]
        f=w/(name+'.cpp');f.write_text('#define TS_R55_PAIR 1\n'+s);obj=w/(name+'.o')
        flags=(base/f'source/Lib/{lib}/CMakeFiles/{lib}.dir/flags.make').read_text().splitlines();cmd=['c++']
        for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):cmd+=shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(k+' =')))
        subprocess.run([*cmd,'-I',str(ROOT/'source/Lib'/lib),'-c',str(f),'-o',str(obj)],cwd=base,check=True);objs.append(str(obj))
    app=base/'source/App/DecoderApp';lk=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=lk.index('-o');lk[i+1]=str(w/'DecoderApp');lk[i:i]=objs
    lk.insert(lk.index('../../../lib/libCommonLib.a'),str(base/'lib/libEncoderLib.a'));subprocess.run(lk,cwd=app,check=True)


def run(w,n,metadata,census):
    ref,rp=read_arm(folder(n),'reference');sig=ref['signature'];md,rd=check_log(rp/'encode.log',32,False,False)
    d=w/n;d.mkdir(exist_ok=True);f=d/'observed.npz';rec=d/'identity.json';src=next(Path(k) for k in sig['identity'] if k.endswith('.yuv'))
    witness=census/n/'donors.txt.gz';meta=next(v for v in metadata if v['name']==n)
    if sha(src)!=sig['identity'][str(src)] or sha(witness)!=meta['sample'] or sha(rp/'stream.bin')!=meta['stream']:raise ValueError('sample origin')
    if rec.exists():
        old=json.loads(rec.read_text())
        if old['sample']!=meta['sample'] or old['observed']!=sha(f) or old['program']!=sha(w/'DecoderApp'):raise ValueError('sampling receipt mismatch')
        return
    cases={};expected=0
    for l in gzip.decompress(witness.read_bytes()).decode().splitlines():
        if not l:continue
        v=list(map(int,l.split()));key=tuple(v[:6]);state,mode,exception,rank,mask,signature,last=v[6:13];pairs=v[13:]
        if len(pairs)!=5*mask.bit_count():raise ValueError('truncated donor sample')
        for k in range(0,len(pairs),5):
            i,p,a,q,b=pairs[k:k+5];by=cases.setdefault(i,{})
            if not(mask>>i&1) or abs(a-b)!=1 or key in by:raise ValueError('bad selected pair')
            data=' '.join(map(str,[*key,state,state,1,signature,2,p,b,q,a]))
            by[key]=(data,mode,exception,rank,last);expected+=1
    env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
    env.update(TS_R41_FILTER_K='1',TS_R13_DECODE_DIAG='1',TS_R13_DECODE_POC='2147483647',TS_R13_DECODE_MAX_POC='2147483647',
        TS_R13_DECODE_ORIGINAL=str(src),TS_R13_DECODE_ORIGINAL_BITS='8',TS_R13_DECODE_ORIGINAL_FRAME_SKIP=str(sig['start']))
    all_rows=[];passes=[]
    with tempfile.TemporaryDirectory(dir=d) as td:
        path=Path(td)/'edits.txt';env['HHI_R52_EDITS']=str(path)
        for i,keys in sorted(cases.items()):
            path.write_text('\n'.join(v[0] for v in keys.values())+'\n');log=d/f'p{i}.log'
            with log.open('w') as o:rr=subprocess.run([str(w/'DecoderApp'),'-b',str(rp/'stream.bin')],stdout=o,stderr=subprocess.PIPE,text=True,env=env,check=True)
            if md!=check_log(log,32,True,True)[0]:raise ValueError('pair changed output/reference')
            dd={};rate={};seen=[]
            for line in rr.stderr.splitlines():
                if line.startswith('R54_D '):
                    *k,delta=map(int,line.split()[1:]);dd[tuple(k)]=delta
                elif line.startswith('R54_R '):
                    v=list(map(int,line.split()[1:]));rate[tuple(v[:6])]=v
                elif line.startswith(('R52_USED ','R52_RATE_USED ')):seen.append(list(map(int,line.split()[1:])))
            if set(dd)!=set(keys) or set(rate)!=set(keys) or seen!=[[len(keys),len(keys),0]]*2:
                raise ValueError('lost pair events')
            for key,v in rate.items():
                _,mode,e,rank,last=keys[key]
                if v[6]!=mode or v[11]!=e or v[13]==e or not v[8] or not v[9] or v[14]!=last:
                    raise ValueError('native candidate or eligibility changed')
                all_rows.append([*v,dd[key],i])
            passes.append(dict(lower_scan=i,groups=len(keys),log=sha(log),trace=hashlib.sha256(rr.stderr.encode()).hexdigest()))
    if len(all_rows)!=expected:raise ValueError('incomplete donor enumeration')
    arr=np.array(all_rows,dtype=np.int64).reshape(-1,21);np.savez_compressed(f,rows=arr)
    sse,lam,source=original(n,meta['stream'])
    if not source:raise ValueError('expected a true matched lambda')
    publish(rec,json.dumps(dict(name=n,observed=sha(f),sample=sha(witness),program=sha(w/'DecoderApp'),reference=meta['stream'],sample_tus=meta['sample_tus'],
        swaps=expected,passes=passes,bits=[int(x[0]) for x in rd.values()],lambdas=[[lam[i,c].hex() for c in range(3)] for i in range(32)]),indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--census',type=Path,default=ROOT/'runs/ts_r55/census');p.add_argument('--identity',type=Path,required=True)
    p.add_argument('--build',type=Path,default=ROOT/'build/r52-native');a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    if not (w/'DecoderApp').exists():build(a.build.resolve(),w)
    meta=json.loads(a.identity.read_text())
    for n in a.names:run(w,n,meta,a.census.resolve())


if __name__=='__main__':main()
