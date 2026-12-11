#!/usr/bin/env python3
"""Compare the actual luma predictor and signed residual at matched pixels, and count decoded temporal references."""
import argparse
import csv
import hashlib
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
from ts_r42_odds import folder


def build(base,w,transport=False):
    objs=[];inc=f'#include "{ROOT}/scripts/ts_r57_feedback.h"\n'
    for name in ('DecCu','DecLib'):
        lib=ROOT/'source/Lib/DecoderLib';src=(lib/(name+'.cpp')).read_text()
        def at(k,new):
            nonlocal src
            if src.count(k)!=1:raise ValueError(f'feedback site changed {k}')
            src=src.replace(k,new)
        if name=='DecCu':
            k='void DecCu::decompressCtu(';at(k,inc+k)
            k='      m_pcInterPred->xFillIBCBuffer(currCU);';at(k,'      TsR57::observed.collectMotion(currCU);\n'+k)
            k='  ClpRng clpRng = tu.cu->cs->slice->setNewClipRange(true, &m_pcReshape->m_fwdLUT, compID);'
            at(k,k+'\n  TsR57::observed.record(*tu.cu,tu.blocks[compID],piPred,piResi,clpRng,m_pcReshape->m_invLUT,1);')
            k='      currTU.cs->getRecoBuf(currTU.blocks[currCompID]).reconstruct(picRecoBuff, compResiBuf, clpRng);'
            at(k,'      TsR57::observed.record(*currTU.cu,currTU.blocks[currCompID],picRecoBuff,compResiBuf,clpRng,m_pcReshape->m_invLUT,2);\n'+k)
            k='      currTU.cs->getRecoBuf(currTU.blocks[currCompID])\n        .reconstruct(cs.getPredBuf(currTU.blocks[currCompID]), compResiBuf, clpRng);'
            at(k,'      TsR57::observed.record(*currTU.cu,currTU.blocks[currCompID],cs.getPredBuf(currTU.blocks[currCompID]),compResiBuf,clpRng,m_pcReshape->m_invLUT,2);\n'+k)
            k='    cs.getRecoBuf(cu).get(COMP_Y).reconstruct(cs.getRecoBuf(cu).get(COMP_Y), cs.getResiBuf(cu).get(COMP_Y), clpRng);'
            at(k,'    TsR57::observed.record(cu,cu.Y(),cs.getRecoBuf(cu).get(COMP_Y),cs.getResiBuf(cu).get(COMP_Y),clpRng,m_pcReshape->m_invLUT,3);\n'+k)
        else:
            k='void DecLib::executeLoopFilters()';at(k,inc+k)
            k='  m_deblockingFilter.deblockingFilterPic(cs);';at(k,'  TsR57::observed.before(*m_pic);\n'+k)
        f=w/(name+'.cpp');f.write_text(('#define TS_R60_COPY 1\n' if transport else '')+src);obj=w/(name+'.o')
        flags=(base/'source/Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines();cmd=['c++']
        for key in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):cmd+=shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(key+' =')))
        subprocess.run([*cmd,'-I',str(lib),'-c',str(f),'-o',str(obj)],cwd=base,check=True);objs.append(str(obj))
    app=base/'source/App/DecoderApp';lk=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=lk.index('-o');lk[i+1]=str(w/'DecoderApp');lk[i:i]=objs
    subprocess.run(lk,cwd=app,check=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--active',type=Path,default=ROOT/'runs/ts_r54/active')
    p.add_argument('--transport',action='store_true');p.add_argument('--sources',type=Path,default=ROOT/'runs/ts_r58/sources');p.add_argument('--tag',default='r1_h0_m3_f32');p.add_argument('--build',type=Path,default=ROOT/'build/r54-native');a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not (w/'DecoderApp').is_file():build(a.build.resolve(),w,a.transport)
    detail=[];motion=[];ids=[];totals=[];transport=[]
    for name in a.names:
        m,ref=read_arm(folder(name),'reference');ap=a.active/name/a.tag/'ok.json';ac=json.loads(ap.read_text());alt=ap.parent/ac['attempt']
        if sha(alt/'stream.bin')!=ac['outputs']['stream.bin'] or sha(ref/'stream.bin')!=ac['identity']['anchor']:raise ValueError('wrong reality pair')
        sig=m['signature'];src=next(Path(k) for k in sig['identity'] if k.endswith('.yuv'))
        if sha(src)!=sig['identity'][str(src)]:raise ValueError('wrong source')
        env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
        env.update(TS_R13_DECODE_DIAG='1',TS_R13_DECODE_POC='2147483647',TS_R13_DECODE_MAX_POC='2147483647',
            TS_R13_DECODE_ORIGINAL=str(src),TS_R13_DECODE_ORIGINAL_BITS='8',TS_R13_DECODE_ORIGINAL_FRAME_SKIP=str(sig['start']))
        cur=[];dest=w/name;dest.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            if a.transport:
                import numpy as np
                pd=a.sources/name;meta=json.loads((pd/'identity.json').read_text());f=pd/'linear_source_delta.npz'
                if meta['reference']!=sha(ref/'stream.bin') or sha(f)!=meta['delta'] or sha(src)!=meta['original']:raise ValueError('wrong reference MCTF input')
                sz=list(csv.DictReader((pd/'source.csv').open()));pack=np.load(f);delta=pack['changes'];indices={int(v):i for i,v in enumerate(pack['pocs'])}
                source=np.memmap(src,dtype=np.uint8,mode='r');target=Path(tmp)/'filtered.yuv'
                with target.open('wb') as of:
                    for row in sz:
                        i=int(row['poc']);length=int(row['width'])*int(row['height']);offset=(sig['start']+i)*length*3//2
                        active=source[offset:offset+length].astype(np.int16)*4
                        if i in indices:active+=delta[indices[i]]
                        of.write(active.astype('<i2',copy=False).tobytes())
                env['HHI_R60_SOURCE']=str(target)
            for idx,(label,armdir,ts) in enumerate([('anchor',ref,False),('candidate',alt,True)]):
                log=dest/(label+'.log')
                with log.open('w') as dst:rr=subprocess.run([str(w/'DecoderApp'),'-b',str(armdir/'stream.bin')],env={**env,'HHI_R57_FRAMES':tmp,
                    'HHI_R57_CANDIDATE':str(idx)},stdout=dst,stderr=subprocess.PIPE,text=True,check=True)
                if check_log(log,32,True,True)[0]!=check_log(armdir/'encode.log',32,False,ts)[0]:raise ValueError('unexpected native output')
                for ln in rr.stderr.splitlines():
                    if ln.startswith('R57_PAIR '):
                        poc,old,new,valid,changed,n,npix,d0,d1,dp,dr,cross=map(int,ln.split()[1:])
                        if valid and d1-d0!=dp+dr+cross:raise ValueError('hybrid SSE does not sum')
                        cur.append(dict(name=name,poc=poc,source_kind=old,test_kind=new,valid=valid,changed_inputs=changed,pixels=n,
                            changed_prefilter=npix,anchor_sse=d0,test_sse=d1,prediction_only=dp,residual_only=dr,interaction=cross))
                    elif ln.startswith('R60_E '):
                        poc,prev,strict,fd,nc,ch,real,old,fil,energy,oe,fe,osign,fsign=map(int,ln.split()[1:])
                        transport.append(dict(name=name,poc=poc,reference=prev,strict=strict,source_changed=fd,matched_pixels=nc,
                            changed_pixels=ch,present_delta=real,reference_target=old,filtered_target=fil,energy=energy,
                            abs_error_original=oe,abs_error_filtered=fe,same_sign_original=osign,same_sign_filtered=fsign))
                    elif ln.startswith('R57_MOTION '):
                        poc,refp,bi,n,zero_mv,blocks=map(int,ln.split()[1:])
                        motion.append(dict(name=name,arm=label,poc=poc,ref_poc=refp,other_reference_also_used=bi,pixels=n,zero_mv_pixels=zero_mv,cells=blocks))
                ids.append(dict(name=name,arm=label,stream=sha(armdir/'stream.bin'),log=sha(log),trace=hashlib.sha256(rr.stderr.encode()).hexdigest(),decoder=sha(w/'DecoderApp')))
        if len({x['poc'] for x in cur})!=32:raise ValueError('incomplete luma decomposition')
        detail.extend(cur)
        for first in (0,1,9):
            for mask in ('all','same_residual','same_predictor','both_changed','unverified'):
                select=[x for x in cur if x['poc']>=first and (mask=='all' or
                   (mask=='unverified' and not x['valid']) or (x['valid'] and ((mask=='same_residual' and x['changed_inputs']==1) or
                   (mask=='same_predictor' and x['changed_inputs']==2) or (mask=='both_changed' and x['changed_inputs']==3))))]
                sums={k:sum(x[k] for x in select) for k in ('pixels','changed_prefilter','anchor_sse','test_sse','prediction_only','residual_only','interaction')}
                totals.append(dict(name=name,first_poc=first,mask=mask,**sums,actual_delta=sums['test_sse']-sums['anchor_sse']))
    write_csv(out/'pictures.csv',detail);write_csv(out/'motion.csv',motion);write_csv(out/'summary.csv',totals)
    if a.transport:
        if not transport:raise ValueError('empty certified copies')
        write_csv(out/'transport.csv',transport)
    publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
