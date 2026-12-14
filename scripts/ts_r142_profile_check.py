#!/usr/bin/env python3
"""Verify compiled R82/R142 SPS selection using one registered RA fixture. Never encode a picture."""
import argparse
import json
import os
from pathlib import Path
import re
import resource
import shlex
import subprocess

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_r20_window import ROOT,sha
from ts_r79_choice import split_file,type_of
from ts_r85_point import load,verify,require_profile
from ts_wire_replay import unescape

POINT='RA_BQMall_s256_n33_q37'
FILES=ROOT/'docs/experiments/results/r142_mix/fixed_c16/identity.json'
ENV={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_','LD_PRELOAD'))}


def fixture(v):
    path=ROOT/('runs/ts_r114' if v==82 else 'runs/ts_r142')/f'fixed/v{v}'/POINT
    meta,base=verify(path)
    proof=load(FILES)['receipts'][POINT][str(v)]
    if (meta['frames']!=33 or meta['inputs']['version']!=v or sha(path/'ok.json')!=proof['mirror']
        or sha(base/'stream.bin')!=proof['bitstream']):
        raise ValueError('different RA fixture')
    return base


def rbsp(path):
    pieces=[]
    for _,nal in split_file(path)[1]:
        kind,n=type_of(nal)
        if kind==17:pieces.append(unescape(nal[n:]))
    if len(pieces)!=1:raise ValueError('one RA SPS expected')
    return pieces[0]


def damaged(data):
    bits=''.join(format(x,'08b') for x in data)
    i=bits.rfind('1')-3
    if bits[i:i+3]!='111':raise ValueError('expected three enabled tools')
    return int(bits[:i]+'0'+bits[i+1:],2).to_bytes(len(data),'big')


def writer_order(pictures):
    # In this RA fixture EncAppCfg appends shortened RPLs for GOP
    # entries whose requested references precede the first IDR.
    cfg=ROOT/'scripts/HHI测试cfg/RAeu/cfg/encoder_randomaccess_nx2High.cfg'
    order=[];extra=[]
    for line in re.findall(r'^Frame\d+\s*:\s*(.*)$',cfg.read_text(),re.M):
        fields=line.split()
        poc=int(fields[1]);n0=int(fields[16]);n1=int(fields[18+n0])
        refs=fields[17:17+n0]+fields[19+n0:19+n0+n1]
        if len(refs)!=n0+n1:raise ValueError('bad RA reference list')
        order.append(poc)
        if any(int(d)>poc for d in refs):extra.append(poc)
    if [0,*order]!=list(pictures) or len(order)!=32:raise ValueError('unexpected RA POCs')
    return order+extra


def run(cmd,log,env=ENV,expect_error=None):
    with log.open('xb') as f:
        test=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,cwd=log.parent,env=env,timeout=120)
    text=log.read_text(errors='replace')
    if expect_error:
        if test.returncode==0 or expect_error not in text or re.search('^POC ',text,re.M):
            raise ValueError('wrong rejection in '+str(log))
    elif test.returncode:
        raise ValueError('command failed, see '+str(log))
    return text


def probe(build,out):
    flags=(build/'source/Lib/EncoderLib/CMakeFiles/EncoderLib.dir/flags.make').read_text()
    cc=['c++']
    for tag in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
        cc+=shlex.split(re.search('^'+tag+' = (.*)$',flags,re.M)[1])
    exe=out/'sps_test'
    cc+=[str(ROOT/'scripts/ts_profile_sps_test.cpp'),
         '-o',str(exe),'-Wl,--start-group']
    cc+=[str(build/f'lib/lib{lib}.a') for lib in ('CommonLib','EncoderLib','DecoderLib','Utilities')]
    run([*cc,'-Wl,--end-group'],out/'compile.log')
    return exe


def startup(encoder,version,out):
    # Stop the real EncoderApp after xInitSPS returns, before any picture is read.
    cfg=ROOT/'scripts/HHI测试cfg/RAeu/cfg'
    script=out/'init.gdb'
    publish_text(script,'set confirm off\nset pagination off\nset disable-randomization off\n'
        'set exec-wrapper /usr/bin/stdbuf -oL -eL\ntbreak EncLib::xInitSPS\nrun\nfinish\n'
        'echo STOPPED_AFTER_SPS\\n\nkill\n')
    (out/'empty.yuv').touch(exist_ok=False)
    args=['gdb','-nx','-q','-batch','-x',str(script),'--args',str(encoder),
          '-c',str(cfg/'encoder_randomaccess_nx2High.cfg'),'-c',str(cfg/'per-class/classC_randomaccess.cfg'),
          '-c',str(cfg/'per-sequence/BQMall.cfg'),'--IntraPeriod=64','-i',str(out/'empty.yuv'),'-q','37',
          '-f','33','--FrameSkip=0','-o','/dev/null','-b']
    checks=[('encode',{}),('mode7',{'TS_R82_MODE':'7'}),('mode0',{'TS_R82_MODE':'0'}),
            ('legacy',{'TS_R48_MODE':'1','TS_R66_MODE':'1','TS_R69_MODE':'1','TS_R82_MODE':'4'})]
    for key,overrides in checks:
        stream=out/(key+'.bin')
        text=run([*args,str(stream)],out/(key+'.log'),{**ENV,**overrides})
        if (stream.stat().st_size or 'STOPPED_AFTER_SPS' not in text or re.search('^POC ',text,re.M) or
            f'TS encoder profile=R{version} selection=TypeDef.h mask=7' not in text or
            f'TS R142 encoder compiled={int(version==142)} enabled={int(version==142)}' not in text):
            raise ValueError('startup selection failed: '+key)
    return dict(checks)


def audit(build,v,out):
    out.mkdir(parents=True,exist_ok=False)
    encoder=build/'bin/EncoderApp';decoder=build/'bin/DecoderApp'
    other=82 if v==142 else 142
    yes=fixture(v);no=fixture(other)
    meta=dict(version=v,fixture=POINT,programs={f.name:sha(f) for f in (encoder,decoder)},
              commands=startup(encoder,v,out),stream=sha(yes/'stream.bin'))
    tool=probe(build,out)
    current=verify(ROOT/'runs/ts_r85/points'/POINT/'reference')[1]
    data=rbsp(yes/'stream.bin')
    order=writer_order(check_log(yes/'decode.log',33,True,True)[0])
    for tag,content,error in [('match',data,None),('wrong',rbsp(no/'stream.bin'),'TS profile mismatch'),
                              ('mask',damaged(data),'TS tool mask mismatch'),
                              ('absent',rbsp(current/'stream.bin'),'Missing TS profile')]:
        p=out/(tag+'.rbsp')
        p.write_bytes(content)
        log=run([tool,p,*map(str,order)],out/('sps_'+tag+'.log'),expect_error=error)
        if not error and f'SPS round trip R{v} ' not in log:raise ValueError('failed SPS round trip')
    text=run([decoder,'-b',yes/'stream.bin'],out/'decode.log',{**ENV,'TS_R82_MODE':'0'})
    if f'TS decoder profile=R{v} selection=TypeDef.h mask=7' not in text:
        raise ValueError('wrong decoder')
    require_profile(out,'RA',v)
    if check_log(out/'decode.log',33,True,True)[0]!=check_log(yes/'decode.log',33,True,True)[0]:
        raise ValueError('mismatched picture hash')
    run([decoder,'-b',no/'stream.bin'],out/'mismatch.log',expect_error=f'TS profile mismatch: decoder R{v}, stream R{other}')
    meta.update(matched_pictures=33,sps_roundtrip=True,rejected=[other,'mask','missing'],
                stale_env_ignored=True,scope='RA SPS startup, header round trip and RA decode only. No LB test and no new video encode.',
                evidence={p.name:sha(p) for p in out.glob('*.log')})
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print('confirmed profile',v,'opposite rejected',other,'matched images',33)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',type=Path,required=True)
    p.add_argument('--profile',type=int,required=True,choices=(82,142))
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    audit(a.build.resolve(),a.profile,a.out.resolve())
