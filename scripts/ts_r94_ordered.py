#!/usr/bin/env python3
"""Match area contrasts to the exact R93 marginals and to the signed R92 reconstructions."""
import argparse
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r77_gate import build
from ts_r80_rank import insert_once
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r93_exposure import collect,R92

WORK=ROOT/'runs/ts_r94'
PACK=struct.Struct('=4H')


def patch(src):
    tag='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,tag,tag+f'\n#include "{ROOT}/scripts/ts_r94_ordered.h"')
    call='[&](){return m_binDecoder.decodeBin(ctxSet(ctxId));}'
    return insert_once(src,call,'[&](){return TsR94::stream.observe(getCtx(),ctxSet(ctxId),area,prevCbf,'+call+');}')


def unpack(blob):
    ev=[]
    for p,v,n,j in PACK.iter_unpack(blob):
        f,b=v%4,v//4
        if not (p<=64 and f<=2 and b<=1 and 1<=n<=16384 and j<=511):
            raise ValueError('invalid observed CBF token')
        ev.append((p,f,n,j,b))
    return ev


def cross(events,name):
    hist=collect(name)
    margins=Counter()
    for p,f,n,r,y in events:
        margins[f,16-n.bit_length(),r,y]+=1
    if len(events)!=sum(sum(v) for v in hist.values()):
        raise ValueError('different number of observed bins')
    for (f,i,j),counts in hist.items():
        if counts!=(margins[f,i,j,0],margins[f,i,j,1]):
            raise ValueError('changed chroma marginals')


def read(name):
    _,stream=verify(R92/'wire'/name)
    m,_,sig,expected,rd=paired(name,'r82')
    exe=WORK/'reader/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')['DecoderApp']:
        raise ValueError('different observer')
    dest=WORK/'data'/name
    dest.mkdir(exist_ok=True,parents=True)
    identity=dict(program=sha(exe),stream=sha(stream/'r92.bin'))
    if not (dest/'ok.json').is_file():
        out=Path(tempfile.mkdtemp(prefix='trial_',dir=dest))
        log=out/'decode.log'
        data=out/'events.bin'
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        with log.open('xb') as fp:
            subprocess.run([str(exe),'-b',str(stream/'r92.bin')],env=dict(env,HHI_R94_OUT=str(data)),
                           stdout=fp,stderr=fp,check=True,cwd=ROOT,timeout=180)
        if check_log(log,sig['frames'],True,True)[0]!=expected:
            raise ValueError('different reconstructed pictures')
        zipped=out/'events.gz'
        zipped.write_bytes(gzip.compress(data.read_bytes(),compresslevel=3,mtime=0))
        if gzip.decompress(zipped.read_bytes())!=data.read_bytes():
            raise ValueError('damaged compression')
        cross(unpack(data.read_bytes()),name)
        sync_files([log,zipped])
        data.unlink()
        publish_text(dest/'ok.json',json.dumps(dict(inputs=identity,attempt=out.name,
                     outputs={v.name:sha(v) for v in (log,zipped)}),indent=2)+'\n')
    record,out=verify(dest)
    if record['inputs']!=identity:
        raise ValueError('orbit changed')
    events=unpack(gzip.decompress((out/'events.gz').read_bytes()))
    cross(events,name)
    return events


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('names',nargs='+')
    a=p.parse_args()
    if a.build:
        reader=WORK/'reader'
        if reader.exists():raise FileExistsError(reader)
        build(ROOT,ROOT/'build/r92',reader,patch)
        files=[reader/'CABACReader.cpp',reader/'Reader.o',reader/'DecoderApp']
        sync_files(files)
        publish_text(reader/'identity.json',json.dumps({k.name:sha(k) for k in files},indent=2)+'\n')
    for name in a.names:
        print(name,len(read(name)),flush=True)
