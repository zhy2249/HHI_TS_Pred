#!/usr/bin/env python3
"""Run the actual EncApp input filter for a bounded window, without quantization, and save only nonzero luma source deltas."""
import argparse
import csv
import json
import os
import shlex
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,read_arm,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder

HOOK=r'''
  if(const char *path=std::getenv("HHI_R58_SOURCE_DIR"))
  {
    CHECK(m_flush || encCfg->m_fieldSeqFlag || encCfg->m_temporalSubsampleRatio!=1 || !encCfg->m_gopBasedTemporalFilterEnabled,
          "input-only measurement requires the registered progressive filter profile");
    const int num=m_frameRcvd-1, width=encCfg->m_sourceWidth-encCfg->m_sourcePadding[0],height=encCfg->m_sourceHeight-encCfg->m_sourcePadding[1];
    const auto original=m_trueOrgPic->get(COMP_Y),filtered=m_filteredOrgPic->get(COMP_Y);
    std::vector<int16_t> delta(width*height);std::vector<uint8_t> raw(width*height);uint64_t oHash=14695981039346656037ULL,fHash=oHash,sse=0,nz=0;
    for(int y=0;y<height;++y)for(int x=0;x<width;++x){
      int o=original.at(x,y),f=filtered.at(x,y),v=f-o;
      CHECK(o<0 || o>1020 || (o&3),"input differs from the registered 8-in-10 profile");
      int i=y*width+x;raw[i]=o/4;delta[i]=int16_t(v);oHash=(oHash^unsigned(o))*1099511628211ULL;
      fHash=(fHash^unsigned(f))*1099511628211ULL;sse+=int64_t(v)*v;nz+=v!=0;
    }
    const std::string stem=std::string(path)+"/"+std::to_string(num);
    {std::ofstream f(stem+".raw",std::ios::binary);f.write(reinterpret_cast<const char*>(raw.data()),raw.size());CHECK(!f,"raw output failed");}
    if(nz){std::ofstream f(stem+".d",std::ios::binary);f.write(reinterpret_cast<const char*>(delta.data()),2*delta.size());CHECK(!f,"filter-difference output failed");}
    std::fprintf(stderr,"R58_SOURCE %d %d %d %llu %llu %llu %llu\n",num,width,height,(unsigned long long)oHash,
         (unsigned long long)fHash,(unsigned long long)sse,(unsigned long long)nz);
    if(eos){std::fflush(stderr);std::fflush(stdout);std::_Exit(0);}
    return true;
  }
'''


def build(base,w):
    app=base/'source/App/EncoderApp';lib=ROOT/'source/App/EncoderApp'
    s=(lib/'EncApp.cpp').read_text();a=s.index('bool EncApp::encodePrep(bool &eos)');i=s.index('  bool keepDoing = false;',a)
    s=s[:i]+HOOK+s[i:];p=w/'EncApp.cpp';p.write_text('#include <fstream>\n'+s);obj=w/'EncApp.o'
    flags=(app/'CMakeFiles/EncoderApp.dir/flags.make').read_text().splitlines();cmd=['c++']
    for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):cmd+=shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(k+' =')))
    subprocess.run([*cmd,'-I',str(lib),'-c',str(p),'-o',str(obj)],cwd=base,check=True)
    lk=shlex.split((app/'CMakeFiles/EncoderApp.dir/link.txt').read_text())
    i=next(i for i,s in enumerate(lk) if s.endswith('/EncApp.cpp.o'));lk[i]=str(obj);lk[lk.index('-o')+1]=str(w/'FilterOnly')
    subprocess.run(lk,cwd=app,check=True)


def collect(w,n):
    ref,rd=read_arm(folder(n),'reference');sig=ref['signature'];src=next(Path(z) for z in sig['identity'] if z.endswith('.yuv'))
    if sha(src)!=sig['identity'][str(src)]:raise ValueError('changed source YUV')
    d=w/n;d.mkdir(exist_ok=True);done=d/'identity.json';pack=d/'linear_source_delta.npz'
    if done.exists():
        v=json.loads(done.read_text())
        if sha(pack)!=v['delta'] or sha(w/'FilterOnly')!=v['program'] or v['reference']!=sha(rd/'stream.bin'):raise ValueError('wrong input filtering receipt')
        return
    with tempfile.TemporaryDirectory(dir=d) as td:
        td=Path(td);cmd=list(ref['encode']);cmd[0]=str(w/'FilterOnly');cmd[cmd.index('-b')+1]=str(td/'unused.bin')
        with (d/'preprocessor.log').open('w') as out:
            rr=subprocess.run(cmd,cwd=ref['cwd'],env={**os.environ,'HHI_R58_SOURCE_DIR':str(td)},stdout=out,stderr=subprocess.PIPE,text=True,check=True)
        data=[];changed=[];ids=[];source=np.memmap(src,dtype=np.uint8,mode='r')
        for l in rr.stderr.splitlines():
            if not l.startswith('R58_SOURCE '):continue
            poc,wi,h,orig,fil,sse,nonzero=map(int,l[11:].split());pixels=wi*h;offset=(poc+sig['start'])*pixels*3//2
            raw=np.fromfile(td/f'{poc}.raw',dtype=np.uint8)
            if not np.array_equal(source[offset:offset+pixels],raw):raise ValueError('actual input differs from original frame start')
            if nonzero:
                dif=np.fromfile(td/f'{poc}.d',dtype='<i2')
                if len(dif)!=pixels or np.count_nonzero(dif)!=nonzero or int((dif.astype(np.int64)**2).sum())!=sse:raise ValueError('lossless source delta mismatch')
                changed.append(dif);ids.append(poc)
            elif sse or orig!=fil:raise ValueError('zero filter difference inconsistent')
            data.append(dict(poc=poc,width=wi,height=h,true_hash=orig,temporal_hash=fil,source_sse=sse,differing_pixels=nonzero))
        if [v['poc'] for v in data]!=list(range(32)):raise ValueError('incomplete preprocessing sequence')
        np.savez_compressed(pack,pocs=np.array(ids,dtype=np.int32),changes=np.array(changed,dtype=np.int16))
        write_csv(d/'source.csv',data)
    publish(done,json.dumps(dict(name=n,reference=sha(rd/'stream.bin'),original=sha(src),program=sha(w/'FilterOnly'),delta=sha(pack),
        states=sha(d/'source.csv'),input_identity=sig['identity'],frames=32,filtered=len(ids)),indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--build',type=Path,default=ROOT/'build/r58-native');p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not (w/'FilterOnly').exists():build(a.build.resolve(),w)
    rows=[];meta=[]
    for n in a.names:
        collect(w,n);d=w/n;v=json.loads((d/'identity.json').read_text());points=list(csv.DictReader((d/'source.csv').open()))
        for z in points:rows.append(dict(name=n,**z))
        meta.append(dict(name=n,receipt=sha(d/'identity.json'),filtered=v['filtered']))
    write_csv(out/'source.csv',rows);publish(out/'identity.json',json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':main()
