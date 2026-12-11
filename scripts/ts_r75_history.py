#!/usr/bin/env python3
"""Directly compare native CTU context fields at entry, exit and the cross-picture CABAC save."""
import argparse
import collections
import json
import os
import shlex
import shutil
import struct
import subprocess
from pathlib import Path
import numpy as np
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder

SOURCE='ea60e53919638d69e015811c2a4af618e0dccb41'


def compile_reader(w,b):
    original=ROOT/'runs/ts_r72/native_v1/DecoderApp'
    if sha(b/'bin/DecoderApp')!=sha(original):raise ValueError('native library build does not match sealed receiver')
    f=w/'source.tar';src=w/'frozen'
    subprocess.run(['git','archive','--format=tar','-o',str(f),SOURCE,'source','thirdparty'],cwd=ROOT,check=True)
    src.mkdir(exist_ok=True);subprocess.run(['tar','-xf',str(f),'-C',str(src)],check=True)
    version_header=ROOT/'source/Lib/CommonLib/version.h'
    shutil.copyfile(version_header,src/'source/Lib/CommonLib/version.h')
    lib=src/'source/Lib/DecoderLib';s=(lib/'DecSlice.cpp').read_text()
    for tag,addition in [('#include "DecSlice.h"',f'#include "{ROOT}/scripts/ts_r75_context.h"'),
        ('    cabacReader.setBinBuffer(getBinVector(ctuXPosInCtus));','    TsR75::observation.record(cabacReader.getCtx(),getBinVector(ctuXPosInCtus),slice->m_poc,ctuRsAddr,0,storeContexts(slice,ctuXPosInCtus,ctuYPosInCtus));'),
        ('    if (storeContexts(slice, ctuXPosInCtus, ctuYPosInCtus))','    TsR75::observation.record(cabacReader.getCtx(),getBinVector(ctuXPosInCtus),slice->m_poc,ctuRsAddr,1,storeContexts(slice,ctuXPosInCtus,ctuYPosInCtus));')]:
        if s.count(tag)!=1:raise ValueError('CTU observation site changed')
        s=s.replace(tag,tag+'\n'+addition if tag.startswith('#') else addition+'\n'+tag)
    file=w/'DecSlice.cpp';file.write_text(s)
    flags=(b/'source/Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines();cc=['c++']
    for key in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
        vals=shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(key+' =')))
        cc.extend(v.replace(str(ROOT/'source/'),str(src/'source/')).replace(str(ROOT/'thirdparty/'),str(src/'thirdparty/')) for v in vals)
    obj=w/'DecSlice.o';subprocess.run([*cc,'-I',str(lib),'-c',str(file),'-o',str(obj)],cwd=b,check=True)
    app=b/'source/App/DecoderApp';link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=link.index('-o');link[i+1]=str(w/'DecoderApp');link.insert(i,str(obj))
    subprocess.run(link,cwd=app,check=True)
    publish(w/'build.json',json.dumps(dict(revision=SOURCE,decoder=sha(w/'DecoderApp'),native=sha(original),source=sha(file),
        observer=sha(ROOT/'scripts/ts_r75_context.h'),generated_version_header=sha(version_header),library=sha(b/'lib/libDecoderLib.a')),indent=2)+'\n')


def packet(pipe):
    head=pipe.read(32)
    if not head:return None
    if len(head)!=32:raise ValueError('truncated CTU state header')
    magic,poc,address,exit,save,ctx,rice,spatial=struct.unpack('=8I',head)
    if magic!=0x75324354 or ctx<=0 or ctx>100000 or rice>1000 or spatial>ctx or exit>1:raise ValueError('invalid state packet')
    count=1+rice+3*ctx+2*spatial;raw=pipe.read(4*count)
    if len(raw)!=4*count:raise ValueError('truncated native model')
    return (poc,address,exit,save,ctx,rice),spatial,raw


def invoke(exe,stream,log):
    read,write=os.pipe()
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))}
    env['HHI_R75_FD']=str(write)
    with log.open('wb') as out:
        proc=subprocess.Popen([str(exe),'-b',str(stream)],env=env,stdout=out,stderr=subprocess.STDOUT,pass_fds=(write,))
    os.close(write)
    return proc,os.fdopen(read,'rb')


def compare(exe,arms,dest):
    running=[];counts=collections.defaultdict(lambda:collections.Counter());examples=[]
    try:
        for idx,arm in enumerate(arms):
            running.append(invoke(exe,arm[0],dest/f'receive_{idx}.log'))
        while True:
            a=packet(running[0][1]);b=packet(running[1][1])
            if not a or not b:
                if a!=b:raise ValueError('different number of native CTUs')
                break
            if a[0]!=b[0]:raise ValueError('different CTU, slice or native context domain')
            poc,addr,phase,save,n,rice=a[0];group=counts[poc,phase,save]
            keys=('checkpoints','models','rice_fields','spatial_slots','model_differences','stored_differences','effective_differences',
                  'parameter_differences','rice_or_base_differences','spatial_order_differences','spatial_content_differences')
            for key in keys:group[key]+=0
            group.update(checkpoints=1,models=n,rice_fields=rice+1,spatial_slots=a[1])
            if a[2]==b[2]:continue
            aa=np.frombuffer(a[2],dtype=np.dtype('=u4'));bb=np.frombuffer(b[2],dtype=np.dtype('=u4'))
            start=1+rice;end=start+3*n
            group['rice_or_base_differences']+=int(np.sum(aa[:start]!=bb[:start]))
            cm=aa[start:end].reshape(-1,3)!=bb[start:end].reshape(-1,3)
            indices=np.flatnonzero(cm.any(axis=1));group['model_differences']+=len(indices)
            for j,key in enumerate(('stored_differences','effective_differences','parameter_differences')):group[key]+=int(cm[:,j].sum())
            sa=aa[end:].reshape(-1,2);sb=bb[end:].reshape(-1,2)
            if not np.array_equal(sa,sb):
                group['spatial_order_differences']+=1
                if sorted(map(tuple,sa))!=sorted(map(tuple,sb)):group['spatial_content_differences']+=1
            if len(examples)<12:
                examples.append(dict(poc=poc,ctu=addr,phase=phase,temporal_save=save,different_models=len(indices),example_contexts=indices[:10].tolist(),
                                     reference_spatial_slots=len(sa),candidate_spatial_slots=len(sb)))
        for p,_ in running:
            if p.wait(timeout=30):raise ValueError('paired native decoder failed')
    finally:
        for p,fd in running:
            fd.close()
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=5)
                except subprocess.TimeoutExpired:p.kill();p.wait()
    return counts,examples


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    p.add_argument('--build',type=Path,default=ROOT/'build/r72-native');a=p.parse_args();w=a.work.resolve();out=a.out.resolve()
    w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True);exe=w/'DecoderApp'
    if not (w/'build.json').is_file():compile_reader(w,a.build.resolve())
    if sha(exe)!=json.loads((w/'build.json').read_text())['decoder']:raise ValueError('wrong state observation decoder')
    result=[];ids=[];summaries=[];examples=[]
    for i,n in enumerate(a.names):
        ref,d=read_arm(folder(n),'reference');frames=ref['signature']['frames'];anchor=d/'stream.bin';md=check_log(d/'encode.log',frames,False,False)[0]
        trials=[('same_stream',anchor,md)] if i==0 else []
        for v in (69,72):
            loc=ROOT/f'runs/ts_r{v}/wire'/n
            if sha(loc/'wire_m0.bin')!=sha(anchor):raise ValueError('wrong input syntax comparison')
            trials.append((f'R{v}',loc/'wire_m28.bin',md))
        if n=='BQMall_s256_q32':
            home=ROOT/'runs/ts_r54/active'/n/'r1_h0_m3_f32';rec=json.loads((home/'ok.json').read_text());test=home/rec['attempt']
            if sha(test/'stream.bin')!=rec['outputs']['stream.bin'] or rec['identity']['anchor']!=sha(anchor):raise ValueError('wrong differing-history control')
            trials.append(('changed_q',test/'stream.bin',check_log(test/'encode.log',frames,False,True)[0]))
        for label,stream,expect in trials:
            dest=w/n/label;dest.mkdir(parents=True,exist_ok=True);arms=[(anchor,md),(stream,expect)]
            counts,ex=compare(exe,arms,dest);examples.extend(dict(name=n,arm=label,**r) for r in ex)
            for j,(_,m) in enumerate(arms):
                if check_log(dest/f'receive_{j}.log',frames,True,True)[0]!=m:raise ValueError('normal stream did not reconstruct its own pictures')
            if {k[0] for k in counts}!=set(range(frames)):raise ValueError('incomplete temporal context comparison')
            for (i0,phase,save),row in counts.items():result.append(dict(name=n,arm=label,poc=i0,phase=phase,eligible_temporal_save=save,**row))
            sums=collections.Counter()
            for row in counts.values():sums.update(row)
            if label=='same_stream' and (sums['model_differences'] or sums['rice_or_base_differences'] or sums['spatial_order_differences']):
                raise ValueError('measurement fails exact native control')
            if label=='changed_q' and (not sums['model_differences'] or expect==md):raise ValueError('measurement blind to real decision changes')
            summaries.append(dict(name=n,arm=label,frames=frames,temporal_saves=sum(v['checkpoints'] for (_,ph,s),v in counts.items() if ph and s),**sums))
            ids.append(dict(name=n,arm=label,reference=sha(anchor),candidate=sha(stream),decoder=sha(exe),
                receive_logs=[sha(dest/f'receive_{j}.log') for j in (0,1)]))
    write_csv(out/'ctu_groups.csv',result);write_csv(out/'summary.csv',summaries)
    if examples:publish(out/'disagreements.json',json.dumps(examples,indent=2)+'\n')
    publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
