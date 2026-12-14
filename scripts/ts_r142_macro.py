#!/usr/bin/env python3
"""Rehearse the single TypeDef switch on a clean R82 source export and verify release programs against R142."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text,sync_files
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha,git
from ts_r85_point import verify,load,require_profile,params
from ts_r142_observe import WORK,REV

BASE='ebe9fa1c1300bdfef39165a0980312919c74a628'
RESULT=ROOT/'docs/experiments/results/r142_mix'
SWITCH='source/Lib/CommonLib/TypeDef.h'
POINT='RA_BQMall_s256_n33_q37'


def prepare(dst):
    dst.mkdir(parents=True,exist_ok=False)
    args=['git','archive',BASE,'--','CMakeLists.txt','cmake','COPYING','source','thirdparty','models','scripts/*test.cpp']
    with tempfile.TemporaryFile() as archive:
        subprocess.run(args,cwd=ROOT,stdout=archive,check=True)
        archive.seek(0)
        subprocess.run(['tar','-xf','-'],cwd=dst,stdin=archive,check=True)
    patch=subprocess.check_output(['git','diff','--binary',BASE,REV,'--','source'],cwd=ROOT)
    for extra in (['--dry-run'],[]):
        subprocess.run(['patch','-p1','--batch','--fuzz=0',*extra],cwd=dst,input=patch,check=True)
    p=dst/SWITCH
    content=p.read_bytes()
    if content.count(b'#define JVET_BJUT_TS_R142 0')!=1:raise ValueError('unexpected macro')
    p.write_bytes(content.replace(b'#define JVET_BJUT_TS_R142 0',b'#define JVET_BJUT_TS_R142 1'))
    check_source(dst)


def check_source(dst):
    if git('rev-parse','HEAD:source')!=git('rev-parse',REV+':source') or git('status','--porcelain','--','source'):
        raise ValueError('use an unchanged R142 source tree')
    files=subprocess.check_output(['git','ls-tree','-r','-z','--name-only',REV,'--','source'],cwd=ROOT)
    names=files.decode().rstrip('\0').split('\0')
    for file in names:
        expected=(ROOT/file).read_bytes()
        if file==SWITCH:
            expected=expected.replace(b'#define JVET_BJUT_TS_R142 0',b'#define JVET_BJUT_TS_R142 1')
        if (dst/file).read_bytes()!=expected:raise ValueError('not the macro-only variant: '+file)
    return len(names)


def cases():
    for directory in ('fixed_c16','cactus37','mall65','party65'):
        receipts=load(RESULT/directory/'identity.json')['receipts']
        for name,item in receipts.items():yield name,142,item['142']['mirror']
    with (RESULT/'lb_ce7/receiver.csv').open() as fp:
        for row in csv.DictReader(fp):yield row['name'],82,row['receipt']


def run(argv,root,environment,log,limit):
    with log.open('xb') as fp:
        subprocess.run(argv,cwd=root,env=environment,stdout=fp,stderr=subprocess.STDOUT,check=True,timeout=limit)


def audit(dst,out):
    count=check_source(dst)
    programs={k:dst/'bin/release'/k for k in ('EncoderApp','DecoderApp')}
    cache=dst/'build/CMakeCache.txt'
    config=cache.read_text().splitlines()
    if not {'CMAKE_BUILD_TYPE:STRING=Release','CMAKE_CXX_FLAGS:STRING=','NX2_TOPLEVEL_OUTPUT_DIRS:BOOL=ON',
            'NX2_ENABLE_LINK_TIME_OPT:BOOL=ON'}<=set(config):raise ValueError('different default build')
    flags=dst/'build/source/Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make'
    if 'JVET_BJUT_TS_' in flags.read_text():raise ValueError('unexpected macro override')
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_','LD_PRELOAD'))}
    docs=load(RESULT/'build.json')
    if docs['source']!=REV:raise ValueError('wrong selected revision')
    logs=Path(tempfile.mkdtemp(dir=WORK,prefix='macro_qa_'))
    record=[];seen=set()
    for name,v,receipt in cases():
        if name in seen:raise ValueError('duplicate')
        seen.add(name)
        mode,seq,_,span,_=name.split('_')
        if not (mode=='LB' and span=='n32' and v==82 or mode=='RA' and span in ('n33','n65') and v==142):
            raise ValueError('unsupported case')
        m,path=verify(WORK/'fixed'/f'v{v}'/name)
        if sha(path.parent/'ok.json')!=receipt:raise ValueError('changed signature')
        log=logs/(name+'.log')
        run([programs['DecoderApp'],'-b',path/'stream.bin'],ROOT,env,log,180)
        n=m['frames']
        if (check_log(log,n,True,True)[0]!=check_log(path/'decode.log',n,True,True)[0] or
            f'TS R142 decoder compiled=1 enabled={int(v==142)}' not in log.read_text()):
            raise ValueError('macro decode '+name)
        record.append(dict(name=name,version=v,frames=n,receipt=receipt,stream=m['outputs']['stream.bin'],decode=sha(log)))
    if len(record)!=52:raise ValueError('unexpected short panel')
    print('decoder signatures',len(record),sum(r['frames'] for r in record),flush=True)
    old,normal=verify(WORK/'points'/POINT/'candidate')
    cwd,args,inputs=params('BQMall','RA',33,256,37,Path('/home/zhy/videos'))
    if old['signature']['inputs']!=inputs or old['signature']['flags']!=args:raise ValueError('wrong recipe')
    stream=logs/'candidate.bin'
    run([programs['EncoderApp'],*args,'-b',stream],cwd,env,logs/'encode.log',3300)
    run([programs['DecoderApp'],'-b',stream],cwd,env,logs/'decode.log',180)
    require_profile(logs,'RA',142)
    actual=check_log(logs/'encode.log',33,False,True)
    if (actual!=check_log(normal/'encode.log',33,False,True) or
        check_log(logs/'decode.log',33,True,True)[0]!=actual[0] or
        sha(stream)!=old['outputs']['stream.bin']):raise ValueError('macro-only writer trajectory or bytes differ')
    sync_files(logs.iterdir())
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'receiver.csv',record)
    meta=dict(base=BASE,source=REV,tree=git('rev-parse',REV+':source'),tracked_files=count,
          switch=SWITCH,definition='JVET_BJUT_TS_R142 1',header=sha(dst/SWITCH),targets=list(programs),
          commands=['cmake -S . -B build','cmake --build build --target DecoderApp EncoderApp --parallel 1'],
          programs={k:sha(v) for k,v in programs.items()},cmake_cache=sha(cache),compile=sha(flags),
          flags=next(x for x in flags.read_text().splitlines() if x.startswith('CXX_FLAGS =')),
          logs=logs.name,window_count=len(record),picture_count=sum(r['frames'] for r in record),
          normal=POINT,reference=sha(normal.parent/'ok.json'),bitstream=sha(stream),encoder=sha(logs/'encode.log'),
          decoder=sha(logs/'decode.log'),scope='Macro-only default build compatibility. Timings excluded.')
    publish_text(out/'identity.json',json.dumps(meta,indent=2)+'\n')
    print('normal stream',meta['normal'],meta['bitstream'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('prepare','verify'))
    p.add_argument('--dir',type=Path,required=True)
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    if a.action=='prepare':prepare(a.dir.resolve())
    elif a.out:audit(a.dir.resolve(),a.out.resolve())
    else:p.error('--out required for verification')
