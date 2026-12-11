#!/usr/bin/env python3
"""Reprice native last-location, full coefficient, and signed-amplitude spans for committed terminal alternatives."""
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
from ts_r42_odds import folder


def build_probe(base,w,choices=False,sources_only=False):
    objs=[];inc=f'#include "{ROOT}/scripts/ts_r52_price.h"\n'
    for file,library in [('CABACReader','DecoderLib'),('TrQuant','CommonLib')]:
        lib=ROOT/'source/Lib'/library;s=(lib/(file+'.cpp')).read_text()
        if file=='CABACReader':
            at=s.index('void CABACReader::residual_coding_last(');s=s[:at]+inc+s[at:]
            for k,end in enumerate(('last','coef','sign')):
                a=s.index('void CABACReader::residual_coding_'+end+'(');b=s.index('\n{',a)+2
                s=s[:b]+f'\n  TsR52Price::Work::Capture audit(TsR52Price::corpus,tu,compID,{k},getCtx(),m_binDecoder.tsAudit);'+s[b:]
        else:
            a=s.index('bool TrQuant::recCoeffSigns(');e=s.index('\n}\n',a);b=s[a:e]
            if b.count('  return true;')!=1:raise ValueError('sign reconstruction exit changed')
            b=b.replace('  return true;','  TsR52Price::corpus.score(tu,resCompID,m_tempCoeff,[&](){return prdCoeffSigns(tu,resCompID,fwdLUT);});\n  return true;')
            s=s[:a]+inc+b+s[e:]
        path=w/(file+'.cpp');path.write_text(('#define TS_R54_COLLECT 1\n' if choices else '')+s);obj=w/(file+'.o');cmd=['c++']
        if sources_only:continue
        flags=(base/f'source/Lib/{library}/CMakeFiles/{library}.dir/flags.make').read_text().splitlines()
        for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):cmd+=shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(k+' =')))
        subprocess.run([*cmd,'-I',str(lib),'-c',str(path),'-o',str(obj)],cwd=base,check=True);objs.append(str(obj))
    if sources_only:return
    app=base/'source/App/DecoderApp';lk=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    lk[lk.index('-o')+1]=str(w/'DecoderApp');idx=lk.index('-o');lk[idx:idx]=objs
    lk.insert(lk.index('../../../lib/libCommonLib.a'),str(base/'lib/libEncoderLib.a'));subprocess.run(lk,cwd=app,check=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--build',type=Path,default=ROOT/'build/r52-native')
    p.add_argument('--shadow',type=Path,default=ROOT/'runs/ts_r52/shadow');p.add_argument('--distortion',type=Path,required=True)
    p.add_argument('--choices',action='store_true');p.add_argument('--program',type=Path);a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    program=a.program.resolve() if a.program else w/'DecoderApp'
    if not a.program and not program.exists():build_probe(a.build.resolve(),w,a.choices)
    dtable=list(csv.DictReader((a.distortion/'pictures.csv').open()));points=[];pictures=[];ids=[]
    for name in a.names:
        s=a.shadow/name/'ok.json';m=json.loads(s.read_text());ed=s.parent/m['attempt']/'edits.txt.gz'
        _,ref=read_arm(folder(name),'reference');md,rd=check_log(ref/'encode.log',32,False,False)
        if sha(ref/'stream.bin')!=m['anchor'] or sha(ed)!=m['hashes']['edits.txt.gz']:raise ValueError('wrong terminal states')
        dest=w/name;dest.mkdir(exist_ok=True);log=dest/'decode.log';trace=dest/'trace.txt'
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            f=Path(tmp)/'edits.txt';f.write_bytes(gzip.decompress(ed.read_bytes()))
            with log.open('w') as o,trace.open('w') as e:
                subprocess.run([str(program),'-b',str(ref/'stream.bin')],stdout=o,stderr=e,env={**os.environ,'HHI_R52_EDITS':str(f)},check=True)
        if md!=check_log(log,32,True,True)[0]:raise ValueError('frozen q or prediction history changed')
        cur=[];used=None
        for l in trace.read_text().splitlines():
            if l.startswith('R52_RATE_USED '):used=list(map(int,l.split()[1:]))
            if l.startswith('R52_RATE '):
                i,c,k,n,*v=map(int,l.split()[1:]);base=sum(v[:3]);alt=sum(v[3:])
                cur.append(dict(name=name,poc=i,component='YUV'[c],kind=('unchanged_hidden','same_last','changed_last','new_zero','transform_check')[k],
                    tus=n,old_last=v[0],old_coeff=v[1],old_sign=v[2],new_last=v[3],new_coeff=v[4],new_sign=v[5],delta_frac=alt-base))
        if not used or used[0]!=used[1] or used[2]!=0:raise ValueError('incomplete terminal rate coverage')
        pictures.extend(cur)
        dd=[y for y in dtable if y['name']==name]
        if len(dd)!=96:raise ValueError('missing independent filtered D')
        for start in (0,1):
            ch=[v for v in cur if v['poc']>=start];den=sum(int(x[0]) for i,x in rd.items() if i>=start)
            r=sum(v['delta_frac'] for v in ch)/32768;d=sum(float(v['equivalent_D_bits']) for v in dd if int(v['poc'])>=start)
            points.append(dict(name=name,first_poc=start,anchor_bits=den,altered_tus=sum(v['tus'] for v in ch if v['kind']!='unchanged_hidden'),
                new_zero=sum(v['tus'] for v in ch if v['kind']=='new_zero'),transform_check=sum(v['tus'] for v in ch if v['kind']=='transform_check'),
                delta_residual_payload_bits=r,equivalent_filtered_D_bits=d,partial_J_pct=100*(r+d)/den))
        ids.append(dict(name=name,codec=sha(program),trace=sha(trace),input=m['anchor'],edits=sha(ed),restored=32,altered=used[1]))
    write_csv(out/'points.csv',points);write_csv(out/'pictures.csv',pictures);publish(out/'identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
