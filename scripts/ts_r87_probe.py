#!/usr/bin/env python3
"""Count nonempty-suffix opportunities in R82 normal reception, including the dormant population."""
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
from ts_r85_point import verify
from ts_r85_probe import AREA

WORK=ROOT/'runs/ts_r87'


def patch(src):
    loc='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,loc,loc+f'\n#include "{ROOT}/scripts/ts_r87_observe.h"')
    label='sigFlag                 = m_binDecoder.decodeBin(sigCtxId);'
    if src.count(label)!=2:
        raise ValueError('expected ordinary and TS significance sites')
    ordinary='TsR87::remaining(false,!isLast && cctx.isNotFirst(),nextSigPos,minSubPos,numNonZero,remRegBins)'
    ts='TsR87::remaining(true,true,nextSigPos,minSubPos,numNonZero,cctx.remRegBins)'
    for family,k in [('cctx.compID()==COMP_Y?1:2',ordinary),('0',ts)]:
        src=src.replace(label,'sigFlag = TsR87::audit.bin(getCtx(),sigCtxId,'+family+','+k+
                        ',[&](){return m_binDecoder.decodeBin(sigCtxId);});',1)
    return src


def table(blob):
    hist={};totals={}
    for ln in blob.decode().splitlines():
        f,k,j,a,b=map(int,ln.split())
        if not (0<=f<3 and 0<=k<16 and 0<=j<=512 and a>=0 and b>=0):
            raise ValueError('invalid count')
        if j==512:
            totals[f,k]=a
        elif (f,k,j) not in hist:
            hist[f,k,j]=(a,b)
        else:
            raise ValueError('duplicate count')
    if len(totals)!=48 or not hist:
        raise ValueError('incomplete audit')
    for (f,k,j),(a,b) in hist.items():
        totals[f,k]-=a*PRICE[j][0]+b*PRICE[j][1]
    if any(totals.values()):
        raise ValueError('integer charges differ')
    return hist


def observe(name):
    m,base=verify(AREA/'points'/name/'r82')
    exe=WORK/'reader/DecoderApp'
    path=WORK/'hist'/name
    path.mkdir(parents=True,exist_ok=True)
    sig=dict(receipt=sha(AREA/'points'/name/'r82/ok.json'),decoder=sha(exe))
    if (path/'ok.json').exists():
        if verify(path)[0]['inputs']!=sig:
            raise ValueError('different input')
        return
    out=Path(tempfile.mkdtemp(prefix='probe_',dir=path))
    log=out/'decode.log'
    counts=out/'counts.txt'
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
    with log.open('xb') as fp:
        subprocess.run([str(exe),'-b',str(base/'stream.bin')],cwd=m['cwd'],
                       env=dict(env,HHI_R87_OUTPUT=str(counts)),stdout=fp,stderr=subprocess.STDOUT,check=True,timeout=180)
    n=m['signature']['frames']
    if check_log(log,n,True,True)[0]!=check_log(base/'encode.log',n,False,True)[0]:
        raise ValueError('observer changed pixels')
    hist=table(counts.read_bytes())
    packed=out/'counts.gz'
    packed.write_bytes(gzip.compress(counts.read_bytes(),mtime=0))
    if table(gzip.decompress(packed.read_bytes()))!=hist:
        raise ValueError('damaged output')
    sync_files([log,packed])
    counts.unlink()
    all_bins=sum(sum(v) for v in hist.values())
    hit=sum(sum(v) for (_,k,_),v in hist.items() if k)
    publish_text(path/'ok.json',json.dumps(dict(inputs=sig,attempt=out.name,bins=all_bins,triggered=hit,
                 picture_bits=m['vcl_log_bits'],outputs={p.name:sha(p) for p in (log,packed)}),indent=2)+'\n')
    print(name,all_bins,hit,flush=True)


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
        observe(name)
