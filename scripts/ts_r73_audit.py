#!/usr/bin/env python3
"""Poison unobserved sign tails in the registered normal application, retaining full independent bitstream/hash checks."""
import argparse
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


def build(seal,w):
    receipt=json.loads((seal/'ok.json').read_text());source=seal/'source-tree/source/Lib/CommonLib';b=seal/'build'
    flags=(b/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make').read_text().splitlines();cc=['c++','-DJVET_BJUT_TS_R73_AUDIT=1']
    for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):cc+=shlex.split(next(z.split('=',1)[1] for z in flags if z.startswith(k+' =')))
    obj=w/'Unit.o';subprocess.run([*cc,'-I',str(source),'-c',str(source/'Unit.cpp'),'-o',str(obj)],cwd=b,check=True)
    for n in ('EncoderApp','DecoderApp'):
        app=b/'source/App'/n;link=shlex.split((app/'CMakeFiles'/f'{n}.dir/link.txt').read_text())
        i=link.index('-o');link[i+1]=str(w/n);link.insert(i,str(obj));subprocess.run(link,cwd=app,check=True)
    publish(w/'audit_build.json',json.dumps(dict(seal=sha(seal/'ok.json'),code=receipt['inputs'],object=sha(obj),
        programs={n:sha(w/n) for n in ('EncoderApp','DecoderApp')}),indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--seal',required=True,type=Path);p.add_argument('--work',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path);p.add_argument('--version',type=int,choices=(69,72),default=72);p.add_argument('--mode',type=int,default=7);a=p.parse_args()
    w=a.work.resolve();out=a.out.resolve();w.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True);seal=a.seal.resolve();program=w/'audit_build.json'
    if not program.is_file():build(seal,w)
    prog=json.loads(program.read_text())
    if prog['seal']!=sha(seal/'ok.json') or any(sha(w/k)!=v for k,v in prog['programs'].items()):raise ValueError('different diagnostic build')
    rows=[];points=[];ids=[]
    for n in a.names:
        ref,d=read_arm(folder(n),'reference');frames=ref['signature']['frames'];dest=w/n;dest.mkdir(exist_ok=True);ok=dest/'ok.json'
        expected=ROOT/f'runs/ts_r{a.version}/wire'/n/f'wire_m{a.mode*4}.bin'
        inputs=dict(name=n,source=sha(d/'stream.bin'),expected=sha(expected),build=sha(program),version=a.version,mode=a.mode)
        if ok.exists():
            rec=json.loads(ok.read_text());sub=dest/rec['attempt']
            if rec['inputs']!=inputs or any(sha(sub/k)!=v for k,v in rec['files'].items()):raise ValueError('verification attempt differs')
        else:
            sub=Path(tempfile.mkdtemp(prefix='attempt_',dir=dest));stream=sub/'stream.bin';enc=list(ref['encode'])
            enc[0]=str(w/'EncoderApp');enc[enc.index('-b')+1]=str(stream)
            env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))}
            env.update({f'TS_R{a.version}_MODE':str(a.mode),'TS_R73_POISON':'1'})
            dec=[str(w/'DecoderApp'),'-b',str(stream)]
            for label,cmd in [('encode',enc),('decode',dec)]:
                with (sub/(label+'.log')).open('xb') as log,(sub/(label+'.stderr')).open('xb') as err:
                    subprocess.run(cmd,cwd=ref['cwd'],env=env,stdout=log,stderr=err,check=True,timeout=frames*225)
            if sha(stream)!=inputs['expected']:raise ValueError('poisoned inactive sign tail affects final stream')
            md,_=check_log(d/'encode.log',frames,False,False)
            if check_log(sub/'encode.log',frames,False,True)[0]!=md or check_log(sub/'decode.log',frames,True,True)[0]!=md:
                raise ValueError('wrong reconstructed pictures under tail poisoning')
            files={k:sha(sub/k) for k in ('stream.bin','encode.log','decode.log','encode.stderr','decode.stderr')}
            rec=dict(inputs=inputs,attempt=sub.name,files=files,encode=enc,decode=dec)
            rfile=sub/'receipt.json';rfile.write_text(json.dumps(rec,indent=2)+'\n');os.link(rfile,ok)
        for label in ('encode','decode'):
            totals=[0,0,0,0]
            for ln in (sub/(label+'.stderr')).read_text().splitlines():
                if not ln.startswith('R73_COPY '):continue
                site,count,capacity,live,zero,size=map(int,ln.split()[1:])
                if live>capacity or zero>count:raise ValueError('bad sign allocation')
                rows.append(dict(name=n,app=label,site=site,copies=count,allocated=capacity,copied=live,empty=zero,object_size=size))
                for i,v in enumerate((count,capacity,live,zero)):totals[i]+=v
            points.append(dict(name=n,app=label,copies=totals[0],allocated_bytes=totals[1],copied_bytes=totals[2],
                empty=totals[3],saved_bytes=totals[1]-totals[2],verified_md5=frames))
        ids.append(dict(name=n,receipt=sha(ok)))
    write_csv(out/'copies.csv',rows);write_csv(out/'points.csv',points);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
