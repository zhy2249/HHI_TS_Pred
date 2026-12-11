#!/usr/bin/env python3
"""Link the R53 native shadow with the encoder's actual final SSE and lambda observation enabled."""
import argparse
import json
import shlex
import subprocess
from pathlib import Path

from ts_r20_group_replay import ROOT
from ts_r20_results import publish
from ts_r20_window import sha


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build',type=Path,default=ROOT/'build/r53-audit')
    p.add_argument('--work',type=Path,required=True);a=p.parse_args();b=a.build.resolve();w=a.work.resolve();w.mkdir(parents=True,exist_ok=True)
    lib=ROOT/'source/Lib/EncoderLib';s=(lib/'EncGOP.cpp').read_text()
    k='#if JVET_BJUT_TS_R52\n    static const bool recordTerminalRD='
    if s.count(k)!=1:raise ValueError('native SSE/lambda hook moved')
    f=w/'EncGOP.cpp';f.write_text(s.replace(k,'#if 1\n    static const bool recordTerminalRD='))
    flags=(b/'source/Lib/EncoderLib/CMakeFiles/EncoderLib.dir/flags.make').read_text().splitlines();cmd=['c++']
    for key in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):cmd+=shlex.split(next(v.split('=',1)[1] for v in flags if v.startswith(key+' =')))
    obj=w/'EncGOP.o';subprocess.run([*cmd,'-I',str(lib),'-c',str(f),'-o',str(obj)],cwd=b,check=True)
    app=b/'source/App/EncoderApp';link=shlex.split((app/'CMakeFiles/EncoderApp.dir/link.txt').read_text());i=link.index('-o')
    link[i+1]=str(w/'EncoderApp');link.insert(i,str(obj));subprocess.run(link,cwd=app,check=True)
    publish(w/'identity.json',json.dumps(dict(source=sha(f),baseline=sha(b/'bin/EncoderApp'),probe=sha(w/'EncoderApp')),indent=2)+'\n')


if __name__=='__main__':main()
