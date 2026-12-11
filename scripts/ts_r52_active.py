#!/usr/bin/env python3
"""Native terminal-sign experiment with separately observed component SSE, lambda, and complete encoded bytes."""
import argparse
import csv
import fcntl
import json
import math
import os
import struct
import subprocess
import tempfile
from pathlib import Path

from check_bugfix_anchor import check_log
from ts_r20_results import read_arm,write_csv,publish
from ts_r20_window import ROOT,sha
from ts_r31_report import arm
from ts_r42_odds import folder
from ts_r48_native_report import time_used


def hexfp(s):return struct.unpack('>d',int(s,16).to_bytes(8,'big'))[0]


def run(name,mask48,hide,frames,binfolder,work,refine=0,verify_fast=False,phase=0,reference_policy=0,sign_budget=0):
    reference,ref=read_arm(folder(name),'reference');arm_name=f'h{hide}_m{mask48}_f{frames}'
    arm_name=f'r{refine}_'+arm_name if refine else arm_name
    arm_name=f'p{phase}_'+arm_name if phase else arm_name
    arm_name=f't{reference_policy}_'+arm_name if reference_policy else arm_name
    arm_name=f'b{sign_budget}_'+arm_name if sign_budget else arm_name
    parent=work/name/(('check_'+arm_name) if verify_fast else arm_name)
    parent.mkdir(parents=True,exist_ok=True);ok=parent/'ok.json';enc=binfolder/'EncoderApp';dec=binfolder/'DecoderApp'
    identity=dict(name=name,frames=frames,R48=mask48,R52=hide,base=reference['signature']['anchor'],
        anchor=sha(ref/'stream.bin'),encoder=sha(enc),decoder=sha(dec))
    if refine:identity['R54_refine']=refine
    if verify_fast:identity['R56_full_check']=True
    if phase:identity['R57_phase']=phase
    if reference_policy:identity['R58_policy']=reference_policy
    if sign_budget:identity['R59_sign_budget']=sign_budget
    for k,v in reference['signature']['identity'].items():
        if k.endswith(('.yuv','.cfg')) and sha(Path(k))!=v:raise ValueError('changed input')
    with (parent/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if ok.exists():
            saved=json.loads(ok.read_text());dst=parent/saved['attempt']
            if saved['identity']!=identity or any(sha(dst/k)!=v for k,v in saved['outputs'].items()):raise ValueError('stale active experiment')
            return saved
        dst=Path(tempfile.mkdtemp(prefix='attempt_',dir=parent));stream=dst/'stream.bin';encode=list(reference['encode']);encode[0]=str(enc)
        encode[encode.index('-b')+1]=str(stream);encode[encode.index('-f')+1]=str(frames)
        decode=[str(dec),'-b',str(stream)];env={k:v for k,v in os.environ.items() if not k.startswith('TS_')}
        info=dict(identity=identity,attempt=dst.name,encode=encode,decode=decode,cpu=sorted(os.sched_getaffinity(0)),cwd=reference['cwd'])
        (dst/'plan.json').write_text(json.dumps(info,indent=2)+'\n')
        for label,cmd,extra in [('encode',encode,dict(TS_R52_PICTURE_J='1',TS_R52_MODE=str(hide),TS_R48_MODE=str(mask48),TS_R54_REFINE=str(refine),TS_R54_STATS='1' if refine else '0',TS_R56_CHECK=str(int(verify_fast)),TS_R57_PHASE=str(phase),TS_R58_POLICY=str(reference_policy),TS_R59_BUDGET=str(sign_budget),**({'TS_R58_SOURCE_STATS':'1'} if reference_policy else {}))),('decode',decode,{})]:
            with (dst/(label+'.log')).open('xb') as o,(dst/(label+'.stderr')).open('xb') as e:
                subprocess.run(cmd,cwd=reference['cwd'],env={**env,**extra},stdout=o,stderr=e,check=True,timeout=10800)
        em,rr=check_log(dst/'encode.log',frames,False,True);dm,_=check_log(dst/'decode.log',frames,True,True)
        a,ar=check_log(ref/'encode.log',32,False,False)
        if em!=dm:raise ValueError('terminal sign reconstruction mismatches its active encoder')
        if frames==32 and not hide and not mask48 and refine in (0,2) and sha(stream)!=identity['anchor']:raise ValueError('off implementation changed Current')
        ls={}
        for line in (dst/'encode.stderr').read_text().splitlines():
            if line.startswith('R52_RD '):
                i,c,w,h,sse,g=line.split()[1:];key=int(i),int(c)
                if key in ls:raise ValueError('duplicate native RD measurement')
                ls[key]=int(w),int(h),int(sse),float.fromhex(g)
        if len(ls)!=3*frames:raise ValueError('missing native final RD measurement')
        from ts_native_rd_reference import original as original_rd
        original,original_lambdas,sse_origin=original_rd(name,identity['anchor'])
        if not sse_origin:
            off=work/name/'h0_m0_f32/ok.json'
            if off.is_file():
                v=json.loads(off.read_text());q=off.parent/v['attempt']/'pictures.csv'
                if sha(q)!=v['outputs']['pictures.csv'] or v['identity']['anchor']!=identity['anchor']:raise ValueError('wrong off comparison')
                for x in csv.DictReader(q.open()):
                    for c in range(3):
                        original[int(x['poc']),c]=int(x['SSE_'+'YUV'[c]])
                        original_lambdas[int(x['poc']),c]=float.fromhex(x['lambda_'+'YUV'[c]])
                sse_origin='same-bitstream native R52 off'
        pics=[]
        for i,r in rr.items():
            row=dict(poc=i,anchor_bits=int(ar[i][0]),bits=int(r[0]),same_md5=int(a[i]==em[i]));equiv=0.
            for c,sym in enumerate('YUV'):
                w,h,v,lam=ls[i,c];snr=hexfp(r[1+c]);old_snr=hexfp(ar[i][1+c])
                # All admitted panels are 8-bit YUV coded at 10 bits; the audited program reports peak 1020.
                reconstructed=round(w*h*1020**2*10**(-snr/10)) if snr<999 else 0
                if v!=reconstructed:raise ValueError('active per-component SSE differs from its native hex PSNR')
                row['SSE_'+sym]=v;row['lambda_'+sym]=lam.hex();row['PSNR_'+sym]=snr;row['anchor_PSNR_'+sym]=old_snr
                row['anchor_SSE_'+sym]=original.get((i,c),'');row['anchor_lambda_'+sym]=original_lambdas[i,c].hex() if (i,c) in original_lambdas else ''
                if (i,c) in original:
                    ref_sse=round(w*h*1020**2*10**(-old_snr/10)) if old_snr<999 else 0
                    if ref_sse!=original[i,c] or not math.isfinite(original_lambdas[i,c]) or original_lambdas[i,c]<=0:
                        raise ValueError('anchor native distortion or lambda mismatch')
                    equiv+=(v-original[i,c])/original_lambdas[i,c]
            row['delta_R']=row['bits']-row['anchor_bits'];row['delta_D_equivalent_bits']=equiv if sse_origin else ''
            row['delta_J_equivalent_bits']=row['delta_R']+equiv if sse_origin else ''
            pics.append(row)
        write_csv(dst/'pictures.csv',pics);u,t=time_used(dst/'encode.log')
        info.update(pictures=frames,same_anchor_md5=sum(x['same_md5'] for x in pics),native_user=u,native_elapsed=t,
            anchor_D_lambda=sse_origin,file_bits=8*stream.stat().st_size,reference_file_bits=8*(ref/'stream.bin').stat().st_size if frames==32 else None)
        info['outputs']={k:sha(dst/k) for k in ('stream.bin','encode.log','encode.stderr','decode.log','decode.stderr','pictures.csv','plan.json')}
        rec=dst/'receipt.json';rec.write_text(json.dumps(info,indent=2)+'\n');os.link(rec,ok)
        print(name,frames,'verified frames',len(dm),'same reference',info['same_anchor_md5'],flush=True)
        return info


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+')
    p.add_argument('--refine',type=int,choices=(0,1),default=0);p.add_argument('--r48',type=int,choices=range(4),default=0);p.add_argument('--hide',type=int,choices=(0,1),default=1)
    p.add_argument('--frames',type=int,choices=(1,4,32),default=32);p.add_argument('--bin',type=Path,default=ROOT/'build/r52-native/bin')
    p.add_argument('--work',type=Path,default=ROOT/'runs/ts_r52/active');p.add_argument('--out',type=Path)
    a=p.parse_args();rows=[];ids=[]
    for n in a.names:
        s=run(n,a.r48,a.hide,a.frames,a.bin.resolve(),a.work.resolve(),a.refine)
        arm_name=f'h{a.hide}_m{a.r48}_f{a.frames}';root=a.work/n/(f'r{a.refine}_'+arm_name if a.refine else arm_name);p0=root/s['attempt']/'pictures.csv'
        detail=list(csv.DictReader(p0.open()))
        periods=[('all',0,a.frames)]
        if a.frames==32:periods += [('after_first',1,32),('steady',9,32)]
        for label,start,end in periods:
            q=[v for v in detail if start<=int(v['poc'])<end];r=sum(int(v['delta_R']) for v in q);b=sum(int(v['anchor_bits']) for v in q)
            has=bool(s['anchor_D_lambda'])
            d=sum(float(v['delta_D_equivalent_bits']) for v in q) if has else None
            rows.append(dict(name=n,R48=a.r48,R52=a.hide,**({'R54':a.refine} if a.refine else {}),frames=a.frames,period=label,anchor_bits=b,delta_R=r,
                delta_D_equivalent_bits=d,J_pct=100*(r+d)/b if has else None,
                **{'delta_SSE_'+c:sum(int(v['SSE_'+c])-int(v['anchor_SSE_'+c]) for v in q) if has else None for c in 'YUV'},
                same_anchor_md5=sum(int(v['same_md5']) for v in q),encoder_user=s['native_user']))
        ids.append(dict(name=n,receipt=sha(root/'ok.json')))
    if a.out:
        a.out.mkdir(parents=True,exist_ok=True);write_csv(a.out/'points.csv',rows);publish(a.out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
