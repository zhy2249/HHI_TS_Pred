#!/usr/bin/env python3
"""Test a shared-context geometric-mixture hypothesis without changing a single syntax decision."""
import argparse
import gzip
import json
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text,sync_files
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r77_gate import build
from ts_r80_rank import insert_once
from ts_r85_fit import TRAIN,PRICE
from ts_r85_point import verify,load
from ts_r85_probe import AREA
from ts_r87_probe import table
from ts_r87_pool import fit,project

WORK=ROOT/'runs/ts_r88'


def patch(src):
    token='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,token,token+f'\n#include "{ROOT}/scripts/ts_r87_observe.h"')
    token='gtX            = m_binDecoder.decodeBin(ctxId);'
    return insert_once(src,token,"""if (k>=4)
        {
          CHECK(k>7 || cctx.greaterXCtxIdAbs(4,ctxOff)!=ctxId,"different shared continuation path");
          const int family=nextSigPos==cctx.scanPosLast()?0:(cctx.compID()==COMP_Y?1:2);
          gtX = TsR87::audit.bin(getCtx(),ctxId,family,8-k,[&](){return m_binDecoder.decodeBin(ctxId);});
        }
        else gtX = m_binDecoder.decodeBin(ctxId);""")


def collect(name):
    metadata,normal=verify(AREA/'points'/name/'r82')
    dest=WORK/'read'/name
    dest.mkdir(exist_ok=True,parents=True)
    exe=WORK/'reader/DecoderApp'
    inputs=dict(stream=sha(normal/'stream.bin'),reader=sha(exe))
    if not (dest/'ok.json').exists():
        tmp=Path(tempfile.mkdtemp(prefix='threshold_',dir=dest))
        text=tmp/'counts.txt'
        log=tmp/'decode.log'
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        with log.open('xb') as fp:
            subprocess.run([str(exe),'-b',str(normal/'stream.bin')],env=dict(env,HHI_R87_OUTPUT=str(text)),
                           stdout=fp,stderr=subprocess.STDOUT,cwd=metadata['cwd'],check=True,timeout=300)
        n=metadata['signature']['frames']
        if check_log(log,n,True,True)[0]!=check_log(normal/'encode.log',n,False,True)[0]:
            raise ValueError('changed reconstruction')
        compressed=tmp/'counts.gz'
        compressed.write_bytes(gzip.compress(text.read_bytes(),mtime=0))
        if table(gzip.decompress(compressed.read_bytes()))!=table(text.read_bytes()):
            raise ValueError('bad summary')
        sync_files([compressed,log])
        text.unlink()
        publish_text(dest/'ok.json',json.dumps(dict(attempt=tmp.name,inputs=inputs,
                     outputs={f.name:sha(f) for f in (log,compressed)}),indent=2)+'\n')
    m,path=verify(dest)
    if m['inputs']!=inputs:
        raise ValueError('different received source')
    return table(gzip.decompress((path/'counts.gz').read_bytes()))


def check(h,family,model,name):
    rows=[]
    for k in range(4,8):
        n=ones=estimate=cost=independent=0
        for (f,index,j),(zero,one) in h.items():
            if f!=family or index!=8-k:
                continue
            n+=zero+one
            ones+=one
            estimate+=(zero+one)*(2*j+1)
            def diff(m):
                q=project(m[index-1],j)
                return zero*(PRICE[q][0]-PRICE[j][0])+one*(PRICE[q][1]-PRICE[j][1])
            cost+=diff(model['pools'])
            independent+=diff(model['masses'])
        if rows and n!=rows[-1]['ones']:
            raise ValueError('continuation count is not the previous hit count')
        rows.append(dict(name=name,family=family,k=k,events=n,ones=ones,p1024=estimate,
                         delta_q15=cost,independent_q15=independent))
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('names',nargs='+')
    a=p.parse_args()
    if a.build:
        target=WORK/'reader'
        if target.exists():
            raise FileExistsError(target)
        build(ROOT,ROOT/'build/r85-probe',target,patch)
    dev={name:collect(name) for name in TRAIN}
    models=[]
    # Four rows only. Reverse k so nonincreasing pooled odds mean a
    # nondecreasing continuation tilt. The unused slots have no weight.
    for family in range(3):
        raw=fit(dev.values(),family)['masses'][:4]
        blocks=[]
        for x,y in raw:
            blocks.append((1,x,y))
            while len(blocks)>1 and blocks[-2][1]*blocks[-1][2]<blocks[-1][1]*blocks[-2][2]:
                last=blocks.pop()
                blocks.append(tuple(a+b for a,b in zip(blocks.pop(),last)))
        models.append(dict(masses=raw,pools=[(u,v) for n,u,v in blocks for _ in range(n)]))
    rows=[];inputs={}
    for name in a.names:
        hist=collect(name)
        inputs[name]=sha(WORK/'read'/name/'ok.json')
        vals=[r for f in range(3) for r in check(hist,f,models[f],name)]
        rows.extend(vals)
        print(name,len(hist),[(sum(x['events'] for x in vals if x['family']==f),
               round(sum(x['delta_q15'] for x in vals if x['family']==f)/32768,3)) for f in range(3)],flush=True)
    a.out.mkdir(parents=True,exist_ok=True)
    write_csv(a.out/'thresholds.csv',rows)
    publish_text(a.out/'identity.json',json.dumps(dict(training=TRAIN,models=models,inputs=inputs,
                 observation='fixed R82 bins, Q15 estimates only'),indent=2)+'\n')


if __name__=='__main__':
    main()
