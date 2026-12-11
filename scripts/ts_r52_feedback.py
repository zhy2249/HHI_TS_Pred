#!/usr/bin/env python3
"""Partition measured final SSE by matched native TU geometry and signed coefficients on the same source pixels."""
import argparse
import csv
import gzip
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT,build_reader
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder

LABELS=('different_geometry','same_geometry_same_q_and_labels','same_geometry_same_q_changed_labels','same_geometry_changed_q','missing_leaf')


def leaves(text):
    by={}
    for l in text.splitlines():
        if not l.startswith('R52_LEAF '):continue
        poc,c,x,y,w,h,*v=map(int,l.split()[1:]);key=x,y,w,h
        dst=by.setdefault((poc,c),{})
        if key in dst:raise ValueError('duplicate native leaf')
        dst[key]=v
    return by


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('name');p.add_argument('--case',type=Path,required=True)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r52-native')
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not (w/'DecoderApp').exists():
        src=(ROOT/'source/Lib/DecoderLib/DecCu.cpp').read_text();key='void DecCu::decompressCtu(';s='      m_pcInterPred->xFillIBCBuffer(currCU);'
        if src.count(key)!=1 or src.count(s)!=1:raise ValueError('native reconstruction hooks moved')
        src=src.replace(key,f'#include "{ROOT}/scripts/ts_r52_topology.h"\n'+key).replace(s,'      TsR52Topology::record(currCU);\n'+s)
        build_reader(src,a.build.resolve(),w)
    ref,rd=read_arm(folder(a.name),'reference');receipt=json.loads((a.case/'ok.json').read_text());hw=a.case/receipt['attempt']
    if receipt['identity']['frames']!=32 or receipt['identity']['anchor']!=sha(rd/'stream.bin') or any(sha(hw/k)!=v for k,v in receipt['outputs'].items()):
        raise ValueError('unverified active window')
    r=list(csv.DictReader((hw/'pictures.csv').open()));src=next(Path(k) for k in ref['signature']['identity'] if k.endswith('.yuv'))
    if sha(src)!=ref['signature']['identity'][str(src)]:raise ValueError('changed source')
    sizes={}
    for ln in (hw/'encode.stderr').read_text().splitlines():
        if ln.startswith('R52_RD '):
            _,i,c,x,y,_,_=ln.split();sizes[int(c)]=(int(x),int(y))
    plane_n=[np.prod(sizes[c]) for c in range(3)];frame_n=sum(plane_n);org=np.memmap(src,dtype=np.uint8,mode='r')
    detail=[];idrows=[]
    with tempfile.TemporaryDirectory(dir=w) as temp:
        views=[];tree=[]
        for label,path,enc,ts in [('anchor',rd/'stream.bin',rd/'encode.log',False),('active',hw/'stream.bin',hw/'encode.log',True)]:
            y=Path(temp)/(label+'.yuv');log=w/(a.name+'_'+label+'.log')
            with log.open('w') as o:
                res=subprocess.run([str(w/'DecoderApp'),'-b',str(path),'-o',str(y),'--OutputBitDepth=10','--OutputBitDepthC=10'],
                                 stdout=o,stderr=subprocess.PIPE,text=True,check=True)
            if check_log(log,32,True,True)[0]!=check_log(enc,32,False,ts)[0] or y.stat().st_size!=32*2*frame_n:raise ValueError('bad reconstruction coverage')
            views.append(np.memmap(y,dtype='<u2',mode='r'));tree.append(leaves(res.stderr))
            raw=w/(a.name+'_'+label+'_leaves.gz');saved=gzip.compress(('\n'.join(l for l in res.stderr.splitlines() if l.startswith('R52_LEAF '))+'\n').encode(),mtime=0)
            if raw.exists() and raw.read_bytes()!=saved:raise ValueError('changed leaf population')
            raw.write_bytes(saved);idrows.append(dict(role=label,stream=sha(path),raw=sha(raw),yuv=sha(y),decoder=sha(w/'DecoderApp')))
        for i in range(32):
            for c,sym in enumerate('YUV'):
                width,height=sizes[c];size=plane_n[c];offset=i*frame_n+sum(plane_n[:c])
                source_offset=offset+ref['signature']['start']*frame_n
                original=org[source_offset:source_offset+size].astype(np.int32).reshape(height,width)*4
                before,after=[v[offset:offset+size].astype(np.int32).reshape(height,width) for v in views]
                d0=(before-original)**2;d1=(after-original)**2
                if int(d0.sum())!=int(r[i]['anchor_SSE_'+sym]) or int(d1.sum())!=int(r[i]['SSE_'+sym]):raise ValueError('source/plane SSE mismatch')
                b,t=(v.get((i,c),{}) for v in tree);tags=np.zeros((height,width),dtype=np.uint8)
                covers=[]
                for arm in (b,t):
                    cover=np.zeros_like(tags)
                    for x,y,bw,bh in arm:
                        cover[y:y+bh,x:x+bw]+=1
                    if cover.max()>1:raise ValueError('overlapping native coverage')
                    covers.append(cover)
                for key in b.keys()&t.keys():
                    x,y,bw,bh=key;u=b[key];v=t[key]
                    # Mode, QP, skip, merge, transform and JCCR. Motion and reference pixels may still change.
                    typ=1 if u[-1]==v[-1] and u[:6]==v[:6] else (2 if u[-1]==v[-1] else 3)
                    tags[y:y+bh,x:x+bw]=typ
                tags[(covers[0]==0)|(covers[1]==0)]=4
                for g,tag in enumerate(LABELS):
                    take=tags==g;count=int(take.sum())
                    if count:detail.append(dict(poc=i,component=sym,region=tag,pixels=count,changed_pixels=int(np.count_nonzero(before[take]!=after[take])),
                        anchor_sse=int(d0[take].sum()),test_sse=int(d1[take].sum()),delta_sse=int((d1[take]-d0[take]).sum())))
    write_csv(out/'pictures.csv',detail);total=[]
    for sym in 'YUV':
        for tag in LABELS:
            z=[x for x in detail if x['component']==sym and x['region']==tag]
            total.append(dict(component=sym,region=tag,**{k:sum(x[k] for x in z) for k in ('pixels','changed_pixels','anchor_sse','test_sse','delta_sse')}))
    write_csv(out/'summary.csv',total);publish(out/'identity.json',json.dumps(dict(name=a.name,source=sha(src),data=idrows),indent=2)+'\n')


if __name__=='__main__':main()
