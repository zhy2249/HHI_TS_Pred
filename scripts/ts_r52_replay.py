#!/usr/bin/env python3
"""Replay every sparse alternative produced by the committed native trellis, with actual inverse, scaling and loop filters."""
import argparse
import csv
import gzip
import json
import os
import shlex
import subprocess
import tempfile
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r31_report import arm
from ts_r42_odds import folder


def build_probe(build,w,choices=False,sources_only=False,reference_target=False):
    objs=[]
    for name,lib in [('TrQuant','CommonLib'),('DecCu','DecoderLib'),('DecLib','DecoderLib')]:
        srcdir=ROOT/'source/Lib'/lib;src=(srcdir/(name+'.cpp')).read_text()
        include=f'#include "{ROOT}/scripts/ts_r52_replay.h"\n'
        def hook(k,v):
            nonlocal src
            if src.count(k)!=1:raise ValueError(f'native R52 replay changed {k}')
            src=src.replace(k,v)
        if name=='TrQuant':
            k='void TrQuant::invTransformNxN(';hook(k,include+k)
            k='  CoeffBuf tempCoeff = CoeffBuf(m_tempCoeff, area);\n  if (!skipDequant)'
            hook(k,'  TsR52Replay::probe.inverse(tu,compID,m_tempCoeff,[&](PelBuf &dst){invTransformNxN(tu,compID,dst,cQP,false);});\n'+k)
        elif name=='DecCu':
            k='void DecCu::xIntraRecBlk(';hook(k,include+k)
            for owner,buf in [('tu','piResi'),('currTU','resiBuf')]:
                k=f'    {buf}.scaleSignal({owner}.getChromaAdj(), 0, {owner}.cu->cs->slice->clpRng(compID));'
                hook(k,k+f'\n    TsR52Replay::probe.rescale({owner},compID,{owner}.getChromaAdj(),{owner}.cu->cs->slice->clpRng(compID));')
            k='  ClpRng clpRng = tu.cu->cs->slice->setNewClipRange(true, &m_pcReshape->m_fwdLUT, compID);'
            hook(k,k+'\n  TsR52Replay::probe.reconstructed(tu,compID,piPred,piResi,clpRng,m_pcReshape->m_invLUT);')
            k='      currTU.cs->getRecoBuf(currTU.blocks[currCompID]).reconstruct(picRecoBuff, compResiBuf, clpRng);'
            hook(k,'      TsR52Replay::probe.reconstructed(currTU,currCompID,picRecoBuff,compResiBuf,clpRng,m_pcReshape->m_invLUT);\n'+k)
            k='      currTU.cs->getRecoBuf(currTU.blocks[currCompID])\n        .reconstruct(cs.getPredBuf(currTU.blocks[currCompID]), compResiBuf, clpRng);'
            hook(k,'      TsR52Replay::probe.reconstructed(currTU,currCompID,cs.getPredBuf(currTU.blocks[currCompID]),compResiBuf,clpRng,m_pcReshape->m_invLUT);\n'+k)
        else:
            k='void DecLib::executeLoopFilters()';hook(k,include+k)
            k='  m_deblockingFilter.deblockingFilterPic(cs);';hook(k,'  TsR52Replay::probe.before(*m_pic);\n'+k)
            st=src.index('void DecLib::finishPicture(int &poc');i=src.index('  TsAudit::picture(*m_pic);',st)
            src=src[:i]+'  TsR41Filter::finish(*m_pic);\n'+src[i:]
        file=w/(name+'.cpp');file.write_text(('#define TS_R58_TARGET 1\n' if reference_target else '')+('#define TS_R54_COLLECT 1\n' if choices else '')+src);obj=w/(name+'.o');cmd=['c++']
        if sources_only:continue
        flags=(build/f'source/Lib/{lib}/CMakeFiles/{lib}.dir/flags.make').read_text().splitlines()
        for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):cmd+=shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(k+' =')))
        subprocess.run([*cmd,'-I',str(srcdir),'-c',str(file),'-o',str(obj)],cwd=build,check=True);objs.append(str(obj))
    if sources_only:return
    app=build/'source/App/DecoderApp';link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    link[link.index('-o')+1]=str(w/'DecoderApp');i=link.index('-o');link[i:i]=objs;subprocess.run(link,cwd=app,check=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--shadow',type=Path,default=ROOT/'runs/ts_r52/shadow');p.add_argument('--choices',action='store_true');p.add_argument('--selection',type=Path);p.add_argument('--strategy',choices=['joint','encoder_only'],default='joint');p.add_argument('--program',type=Path);p.add_argument('--linear-target',type=Path);a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    program=a.program.resolve() if a.program else w/'DecoderApp'
    if not a.program and not program.exists():build_probe(a.build.resolve(),w,a.choices or bool(a.linear_target),reference_target=bool(a.linear_target))
    points=[];pictures=[];ids=[]
    for name in a.names:
        sr=a.shadow/name/'ok.json';m=json.loads(sr.read_text());sd=sr.parent/m['attempt'];edits=sd/'edits.txt.gz'
        ref,rp=read_arm(folder(name),'reference');sig=ref['signature']
        if sha(edits)!=m['hashes']['edits.txt.gz'] or m['anchor']!=sha(rp/'stream.bin'):raise ValueError('terminal edits do not match Current')
        selected_count=None
        if a.selection:
            entries=json.loads((a.selection/'subsets.json').read_text())
            entry=next(v for v in entries if v['name']==name and v['strategy']==a.strategy)
            selected=a.selection/a.strategy/(name+'.txt.gz')
            if entry['source']!=sha(edits) or entry['selected']!=sha(selected):raise ValueError('wrong frozen sparse selection')
            original={v for v in gzip.decompress(edits.read_bytes()).decode().splitlines() if v}
            kept=[v for v in gzip.decompress(selected.read_bytes()).decode().splitlines() if v]
            if len(kept)!=len(set(kept)) or len(kept)!=entry['tus'] or not set(kept)<=original:raise ValueError('unverified edit subset')
            edits=selected;selected_count=len(kept)
        src=next(Path(z) for z in sig['identity'] if z.endswith('.yuv'))
        if sha(src)!=sig['identity'][str(src)]:raise ValueError('source signature')
        from ts_native_rd_reference import original as original_rd
        d0,measured,origin=original_rd(name,m['anchor'])
        if not origin:raise ValueError('missing matched final encoder distortion/lambda')
        lamb={i:[measured[i,c] for c in range(3)] for i in range(32)}
        md,rd=check_log(rp/'encode.log',32,False,False);dest=w/name;dest.mkdir(exist_ok=True)
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
        env.update(TS_R13_DECODE_DIAG='1',TS_R13_DECODE_POC='2147483647',TS_R13_DECODE_MAX_POC='2147483647',
            TS_R13_DECODE_ORIGINAL=str(src),TS_R13_DECODE_ORIGINAL_BITS='8',TS_R13_DECODE_ORIGINAL_FRAME_SKIP=str(sig['start']))
        with tempfile.TemporaryDirectory(dir=dest) as t:
            t=Path(t);source_edits=t/'edits.txt';source_edits.write_bytes(gzip.decompress(edits.read_bytes()));yuv=t/'control.yuv';stamps=dest/'stamps.txt'
            env.update(TS_R41_ANCHOR_YUV=str(yuv),TS_R41_STAMPS=str(stamps),HHI_R52_EDITS=str(source_edits))
            if a.linear_target:
                import numpy as np
                tp=a.linear_target/name;tm=json.loads((tp/'identity.json').read_text())
                if tm['reference']!=m['anchor'] or sha(tp/'linear_source_delta.npz')!=tm['delta'] or tm['original']!=sha(src):raise ValueError('wrong native temporal input')
                rows=list(csv.DictReader((tp/'source.csv').open()));pack=np.load(tp/'linear_source_delta.npz');ix={int(v):i for i,v in enumerate(pack['pocs'])}
                delta=pack['changes'];raw=np.memmap(src,dtype=np.uint8,mode='r');linear=t/'filtered_luma.yuv'
                with linear.open('wb') as fw:
                    for row in rows:
                        i=int(row['poc']);size=int(row['width'])*int(row['height']);at=(i+sig['start'])*size*3//2
                        plane=raw[at:at+size].astype(np.int16)*4
                        if i in ix:plane+=delta[ix[i]]
                        fw.write(plane.astype('<i2',copy=False).tobytes())
                env['HHI_R58_FILTERED_ORG']=str(linear)
            for role in (0,1):
                log=dest/f'decode_{role}.log';trace=dest/f'events_{role}.txt';cmd=[str(program),'-b',str(rp/'stream.bin')]
                if not role:cmd+=['-o',str(yuv),'--OutputBitDepth=10','--OutputBitDepthC=10']
                with log.open('w') as o,trace.open('w') as e:subprocess.run(cmd,stdout=o,stderr=e,env=dict(env,TS_R41_FILTER_K=str(role)),check=True,timeout=600)
                if md!=check_log(log,32,True,True)[0]:raise ValueError('original decode/reference changed')
                lines=trace.read_text().splitlines()
                if not role:
                    data=[l[10:] for l in lines if l.startswith('R41_STAMP ')]
                    if len(data)!=32:raise ValueError('incomplete frame stamps')
                    publish(stamps,'\n'.join(data)+'\n');continue
                pre={};final={};n0=n1=-1
                for l in lines:
                    if l.startswith('R52_PRE '):
                        i,c,tu,n,d=map(int,l.split()[1:]);pre[i,c]=tu,n,d
                    elif l.startswith('R41_FILTER '):
                        i,c,base,changed,n=map(int,l.split()[1:]);final[i,c]=base,changed,n
                    elif l.startswith('R52_USED '):
                        n0,n1,missing=map(int,l.split()[1:])
                        if missing:raise ValueError('unseen alternate TU')
                if (selected_count is not None and n0!=selected_count) or n0!=n1 or n0<0 or len(pre)!=96 or len(final)!=96:raise ValueError('incomplete paired inverse response')
                if a.linear_target and sum(l.startswith('R58_D ') for l in lines)!=sum(v[0] for k,v in pre.items() if k[1]==0):
                    raise ValueError('temporal objective did not cover every luma change')
                cur=[]
                for (i,c),(tu,n,d) in sorted(pre.items()):
                    baseline,alt,fc=final[i,c]
                    if d0[i,c]!=baseline:raise ValueError('final native source SSE disagrees with encoder')
                    cur.append(dict(name=name,poc=i,component='YUV'[c],tus=tu,pre_changed=n,pre_delta_sse=d,
                        final_changed=fc,final_delta_sse=alt-baseline,lambda_hex=lamb[i][c].hex(),equivalent_D_bits=(alt-baseline)/lamb[i][c]))
                pictures.extend(cur)
                for i in (0,1):
                    subset=[v for v in cur if v['poc']>=i];bits=sum(int(v[0]) for j,v in rd.items() if j>=i)
                    points.append(dict(name=name,first_poc=i,tus=sum(v['tus'] for v in subset),source_bits=bits,
                        equivalent_D_bits=sum(v['equivalent_D_bits'] for v in subset),
                        D_pct=100*sum(v['equivalent_D_bits'] for v in subset)/bits,
                        **{'delta_SSE_'+c:sum(v['final_delta_sse'] for v in subset if v['component']==c) for c in 'YUV'}))
                ids.append(dict(name=name,source=sha(src),edits=sha(edits),trace=sha(trace),stamps=sha(stamps),tus=n0,restored_md5=32,decoder=sha(program)))
    write_csv(out/'points.csv',points);write_csv(out/'pictures.csv',pictures);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
