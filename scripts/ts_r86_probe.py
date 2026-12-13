#!/usr/bin/env python3
"""Independent replay of current reconstructed grid edges, matched to R85 input rows."""
import argparse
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
from ts_r85_point import verify,load
from ts_r85_probe import AREA
from ts_r85_fit import data

WORK=ROOT/'runs/ts_r86'
EDGE=struct.Struct('=13i')


def patch(src):
    hook='#include "CommonLib/TsTemporal.h"'
    wrapper='return m_binDecoder.decodeBin(Ctx::SkipFlag(ctxId));'
    if src.count(hook)!=1 or src.count(wrapper)!=2:
        raise ValueError('unknown reader')
    return src.replace(hook,hook+f'\n#include "{ROOT}/scripts/ts_r86_observe.h"').replace(
        wrapper,'return TsR86Audit::observed.skip(getCtx(),Ctx::SkipFlag(ctxId),cu.Y(),[&](){'+wrapper+'});')


def probe(name):
    meta,base=verify(AREA/'points'/name/'r82')
    _,events=data(AREA/'observed',name)
    exe=WORK/'reader/DecoderApp'
    source=dict(base=sha(base/'stream.bin'),probe=sha(exe),receipt=sha(AREA/'observed'/name/'ok.json'))
    dst=WORK/'edge'/name
    dst.mkdir(exist_ok=True,parents=True)
    if (dst/'ok.json').exists():
        if verify(dst)[0]['inputs']!=source:
            raise ValueError('different observer')
        return
    out=Path(tempfile.mkdtemp(prefix='events_',dir=dst))
    log=out/'read.log'
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
    path=out/'edge.bin'
    with log.open('xb') as stream:
        subprocess.run([str(exe),'-b',str(base/'stream.bin')],env=dict(env,HHI_R86_EDGE=str(path)),
                       stdout=stream,stderr=subprocess.STDOUT,cwd=meta['cwd'],check=True,timeout=180)
    frames=meta['signature']['frames']
    if check_log(log,frames,True,True)[0]!=check_log(base/'encode.log',frames,False,True)[0]:
        raise ValueError('observer changed pixels')
    b=path.read_bytes()
    if len(b)!=EDGE.size*len(events):
        raise ValueError('missing events')
    for row,e in zip(EDGE.iter_unpack(b),events):
        poc,x,y,w,h,id,k,base_row,bit,l,t,ls,ts=row
        if (poc,x,y,w,h,id,base_row,bit)!=(e.poc,e.x,e.y,e.w,e.h,e.ctx,e.row,e.bit):
            raise ValueError('unequal events')
        if ((l<0)!=(x==0) or (t<0)!=(y==0) or not 0<=ls<=h or not 0<=ts<=w
                or not 0<=k<=int(x>0)+int(y>0)):
            raise ValueError('bad edge shape')
    archive=out/'edges.gz'
    archive.write_bytes(gzip.compress(b,compresslevel=3,mtime=0))
    if gzip.decompress(archive.read_bytes())!=b:
        raise ValueError('serialization')
    sync_files([archive,log])
    path.unlink()
    publish_text(dst/'ok.json',json.dumps(dict(attempt=out.name,inputs=source,count=len(events),
                  outputs={p.name:sha(p) for p in (archive,log)}),indent=2)+'\n')
    print(name,len(events))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('names',nargs='*')
    a=p.parse_args()
    if a.build:
        target=WORK/'reader'
        if target.exists():
            raise FileExistsError(target)
        build(ROOT,ROOT/'build/r85-probe',target,patch)
    for name in a.names:
        probe(name)
