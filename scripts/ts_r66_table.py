#!/usr/bin/env python3
"""Compare every compiled temporal row with Lean and every legal normalized arithmetic range with the native probability model."""
import argparse
import json
import re
import shlex
import subprocess
from pathlib import Path
from ts_r20_group_replay import ROOT
from ts_r20_results import publish
from ts_r20_window import sha


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build',type=Path,default=ROOT/'build/r66-native');p.add_argument('--work',type=Path,required=True)
    p.add_argument('--min-range',type=int,choices=(64,256),default=64)
    p.add_argument('--out',type=Path,required=True);a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True);out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    for name,original in [('coefficientShift','r61_temporal'),('gateShift','r62_zero')]:
        src=(ROOT/'source/Lib/CommonLib/TsTemporalTables.h').read_text()
        pattern=src.split(' '+name+'[',1)[1].split('={',1)[1].split('};',1)[0]
        table=[[int(x.strip()) for x in line.split(',')] for line in re.findall(r'\{([^}]+)\}',pattern)]
        expected=[[int(v) for v in ln.split()] for ln in (ROOT/'docs/experiments/results'/original/'development/table.txt').read_text().splitlines()]
        if table!=expected:raise ValueError('compiled table differs from frozen four-window model')
    cpp=w/'Check.cpp';cpp.write_text(r'''#include "CommonLib/TsTemporalPartition.h"
#include "CommonLib/Contexts.h"
#include <cstdio>
int main(){
  for(int h=-255;h<=255;++h){
    unsigned s=TsTemporal::slots[h+255];if(!s && h)continue;
    std::printf("%d",h);
    for(unsigned j=0;j<512;++j){
      unsigned q=s?TsTemporal::rows[s][j]:j;std::printf(" %u",q);
      for(unsigned low:{0u,32u,63u}){
        BinProbModel_Std native;native.setAdaptRateWeight(18);uint16_t p=uint16_t(64*q+low);
        native.setStateUsed({p,p});
        if(native.mps()!=(q>>8))return 1;
        for(unsigned range=MINIMUM_RANGE;range<=510;++range)if(native.getLPS(range)!=TsTemporal::lps(q,range))return 2;
      }
    }
    std::putchar('\n');
  }
}''')
    cpp.write_text(cpp.read_text().replace('MINIMUM_RANGE',str(a.min_range)))
    base=a.build.resolve();flags=(base/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make').read_text().splitlines();cc=['c++']
    for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):cc.extend(shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(k+' ='))))
    exe=w/'Check';subprocess.run([*cc,str(cpp),str(base/'lib/libCommonLib.a'),'-o',str(exe)],cwd=base,check=True)
    file=w/'rows.txt'
    with file.open('w') as dst:subprocess.run([str(exe)],stdout=dst,check=True)
    checked=subprocess.check_output(['lake','env','lean','--run','CheckJointTemporal.lean',str(file)],cwd=ROOT/'lean',text=True).strip()
    count=len(file.read_text().splitlines())*512*3*(511-a.min_range)
    publish(out/'identity.json',json.dumps(dict(lean=checked,native_range_comparisons=count,minimum_range=a.min_range,maximum_range=510,table=sha(ROOT/'source/Lib/CommonLib/TsTemporalTables.h'),values=sha(file),program=sha(exe)),indent=2)+'\n')


if __name__=='__main__':main()
