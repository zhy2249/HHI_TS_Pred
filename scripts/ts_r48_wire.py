#!/usr/bin/env python3
"""Move actual signed-coefficient bins to CTU reconstruction order and check a separately compiled active decoder."""
import argparse
import json
import shlex
import subprocess
from pathlib import Path
from ts_r20_group_replay import ROOT
from ts_r20_results import publish,write_csv
from ts_r20_window import sha
from ts_r42_odds import folder
from ts_r46_boundary import instrument
from ts_wire_replay import build_probe,run_case


def compile_probe(build,w,ordinary='deferred',compact=False,account=False):
    lib=ROOT/'source/Lib/CommonLib'
    flags=(build/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make').read_text().splitlines()
    src=w/'TrQuant.cpp';src.write_text(('#define TS_R78_RATE 1\n' if account else '')+('#define TS_WIRE_R76 1\n' if compact else '')+('#define TS_WIRE_R66 1\n' if ordinary in ('joint_temporal','joint_online','joint_reduced') else '')+('#define TS_R72_RELATIVE 1\n' if ordinary=='joint_reduced' else '')+'#define TS_R48_WIRE 1\n#define TS_WIRE_R48 1\n#define TS_R48_PAIRED 1\n'+instrument('TrQuant',(lib/'TrQuant.cpp').read_text()))
    cmd=['c++']
    for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):cmd.extend(shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(k+' ='))))
    obj=w/'TrQuant.o';subprocess.run([*cmd,'-I',str(lib),'-c',str(src),'-o',str(obj)],cwd=build,check=True)
    build_probe(build,w,ordinary=ordinary,extra_objects=[obj],compact=compact,account=account)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('names',nargs='+');p.add_argument('--work',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path);p.add_argument('--decoder',type=Path,default=ROOT/'build/r48-native/bin/DecoderApp')
    p.add_argument('--build',type=Path,default=ROOT/'build/r20');a=p.parse_args();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not (w/'DecoderApp').exists():compile_probe(a.build.resolve(),w)
    rows=[];ids=[]
    for name in a.names:
        rows.extend(run_case(w,out,folder(name),a.decoder.resolve(),policies=(0,4,8,12),profile='deferred'))
        ids.append(dict(name=name,active_decoder=sha(a.decoder),control_decoder=sha(w/'DecoderApp'),input=rows[-4]['stream_sha'],
            signed_sources={k:sha(w/k) for k in ('TrQuant.cpp','Reader.cpp','Bin.cpp')}))
    write_csv(out/'wire.csv',rows);publish(out/'wire_identity.json',json.dumps(ids,indent=2)+'\n')


if __name__=='__main__':main()
