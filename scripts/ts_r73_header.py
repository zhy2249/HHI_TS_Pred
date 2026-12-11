#!/usr/bin/env python3
"""Check the whole sign-byte alphabet and compare actual transform-unit object sizes for four internal layouts."""
import argparse
import json
import shlex
import subprocess
from pathlib import Path
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build',type=Path,default=ROOT/'build/r72-native')
    p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    cpp=w/'Sizes.cpp';cpp.write_text(r'''#include "CommonLib/Unit.h"
#include <cstdio>
int main(){
  std::printf("S %zu\n",sizeof(TransformUnit));
  for(unsigned a=0;a<16;++a)for(unsigned b=0;b<2;++b){
    unsigned v=TsSignStorage::pack(bool(b),a);
    std::printf("P %u %u %u %u %u\n",a,b,v,TsSignStorage::bit(v),TsSignStorage::classOf(v));
  }
  for(unsigned n:{0u,1u,4u,16u,64u,256u,4096u})for(unsigned count:{0u,1u,5u,385u,65536u,131073u,0xffffffffu})
    std::printf("L %u %u %u\n",n,count,TsSignStorage::live(n,count));
}''')
    b=a.build.resolve();flags=(b/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make').read_text().splitlines();cc=['c++']
    for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):cc+=shlex.split(next(s.split('=',1)[1] for s in flags if s.startswith(k+' =')))
    results=[];evidence=''
    for layout in range(4):
        exe=w/f'layout_{layout}';subprocess.run([*cc,f'-DJVET_BJUT_TS_R73_LAYOUT={layout}',str(cpp),'-o',str(exe)],cwd=b,check=True)
        s=subprocess.check_output([str(exe)],text=True).splitlines();results.append(dict(layout=layout,sizeof_TransformUnit=int(s[0].split()[1]),binary=sha(exe)))
        if layout==3:
            f=w/'witness.txt';publish(f,'\n'.join(s[1:])+'\n')
            evidence=subprocess.check_output(['lake','env','lean','--run','CheckSignStorage.lean',str(f)],cwd=ROOT/'lean',text=True).strip()
    write_csv(out/'object_sizes.csv',results);publish(out/'identity.json',json.dumps(dict(lean=evidence,header=sha(ROOT/'source/Lib/CommonLib/TsSignStorage.h')),indent=2)+'\n')


if __name__=='__main__':main()
