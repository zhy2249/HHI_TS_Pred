#!/usr/bin/env python3
"""Audit TS group-presence bins before the first active group."""
import argparse
import gzip
import json
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r77_gate import build
from ts_r80_rank import insert_once
from ts_r85_fit import PRICE
from ts_r85_point import verify,load
from ts_r85_probe import AREA

WORK=ROOT/'runs/ts_r89'


def patch(src):
    tag='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,tag,tag+f'\n#include "{ROOT}/scripts/ts_r89_observe.h"')
    tag='sigGroup = m_binDecoder.decodeBin(cctx.sigGroupCtxId(true));'
    return insert_once(src,tag,'sigGroup = TsR89::audit.group(getCtx(),cctx,[&](){return m_binDecoder.decodeBin(cctx.sigGroupCtxId(true));});')


def parse(blob):
    hist={};costs={};bound=set()
    for line in blob.decode().splitlines():
        k,j,z,o=map(int,line.split())
        if j==512:
            costs[k]=z
            bound.add(o)
        else:
            if (k,j) in hist or not 0<=k<64 or not 0<=j<512 or min(z,o)<0:
                raise ValueError('bad joint count')
            hist[k,j]=z,o
    if set(costs)!=set(range(64)) or len(bound)!=1 or max(bound)>63:
        raise ValueError('incomplete data')
    for (k,j),(z,o) in hist.items():
        costs[k]-=z*PRICE[j][0]+o*PRICE[j][1]
    if any(costs.values()):
        raise ValueError('price table mismatch')
    return hist,bound.pop()


def read(name):
    rec,source=verify(AREA/'points'/name/'r82')
    target=WORK/'data'/name
    target.mkdir(parents=True,exist_ok=True)
    exe=WORK/'reader/DecoderApp'
    identity=dict(source=sha(source/'stream.bin'),program=sha(exe))
    if not (target/'ok.json').exists():
        out=Path(tempfile.mkdtemp(prefix='probe_',dir=target))
        log=out/'decode.log';hist=out/'counts.txt'
        env={k:v for k,v in os.environ.items() if not k.startswith(('HHI_R','TS_','DMTCP_'))}
        with log.open('xb') as fp:
            subprocess.run([str(exe),'-b',str(source/'stream.bin')],stdout=fp,stderr=subprocess.STDOUT,
                           env=dict(env,HHI_R89_OUT=str(hist)),check=True,cwd=rec['cwd'],timeout=240)
        n=rec['signature']['frames']
        if check_log(log,n,True,True)[0]!=check_log(source/'encode.log',n,False,True)[0]:
            raise ValueError('different pictures')
        packed=out/'counts.gz'
        packed.write_bytes(gzip.compress(hist.read_bytes(),mtime=0))
        if parse(gzip.decompress(packed.read_bytes()))!=parse(hist.read_bytes()):
            raise ValueError('data loss')
        sync_files([log,packed])
        hist.unlink()
        publish_text(target/'ok.json',json.dumps(dict(inputs=identity,attempt=out.name,
            outputs={p.name:sha(p) for p in (log,packed)}),indent=2)+'\n')
    m,path=verify(target)
    if m['inputs']!=identity:
        raise ValueError('different input')
    return parse(gzip.decompress((path/'counts.gz').read_bytes()))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('names',nargs='+')
    a=p.parse_args()
    if a.build:
        target=WORK/'reader'
        if target.exists():
            raise FileExistsError(target)
        build(ROOT,ROOT/'build/r85-probe',target,patch)
    for name in a.names:
        hist,k=read(name)
        print(name,k,sum(z+o for z,o in hist.values()),sum(z+o for (i,j),(z,o) in hist.items() if i),flush=True)
