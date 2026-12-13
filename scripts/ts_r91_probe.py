#!/usr/bin/env python3
"""Probe explicit CBF prices conditional on causal residual support."""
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
from ts_r87_pool import fit,project
from ts_r87_probe import table

WORK=ROOT/'runs/ts_r91'
LABEL=('root','luma','chroma')


def patch(src):
    hook='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,hook,hook+f'\n#include "{ROOT}/scripts/ts_r91_observe.h"')
    for id,area,f in [('Ctx::QtRootCbf()','cu.Y()','0u'),('ctxSet(ctxId)','area','(area.compID==COMP_Y?1u:2u)')]:
        token='[&](){return m_binDecoder.decodeBin('+id+');}'
        after=('[&](){return TsR87::audit.bin(getCtx(),'+id+','+f+',TsR91::evidence('+area+','+f+'),'+token+');}')
        src=insert_once(src,token,after)
    return src


def collect(name):
    target=WORK/'data'/name
    target.mkdir(exist_ok=True,parents=True)
    prog=WORK/'reader/DecoderApp'
    m,src=verify(AREA/'points'/name/'r82')
    inputs=dict(base=sha(src/'stream.bin'),decoder=sha(prog))
    if not (target/'ok.json').exists():
        out=Path(tempfile.mkdtemp(prefix='cbf_',dir=target))
        log=out/'decode.log';counts=out/'counts.txt'
        env={k:v for k,v in os.environ.items() if not k.startswith(('HHI_R','TS_','DMTCP_'))}
        with log.open('xb') as fp:
            subprocess.run([str(prog),'-b',str(src/'stream.bin')],stdout=fp,stderr=subprocess.STDOUT,
                           env=dict(env,HHI_R87_OUTPUT=str(counts)),check=True,timeout=300,cwd=m['cwd'])
        n=m['signature']['frames']
        if check_log(log,n,True,True)[0]!=check_log(src/'encode.log',n,False,True)[0]:
            raise ValueError('picture mismatch')
        zipped=out/'counts.gz'
        zipped.write_bytes(gzip.compress(counts.read_bytes(),mtime=0))
        if table(gzip.decompress(zipped.read_bytes()))!=table(counts.read_bytes()):
            raise ValueError('changed counts')
        sync_files([log,zipped])
        counts.unlink()
        publish_text(target/'ok.json',json.dumps(dict(inputs=inputs,attempt=out.name,
                 outputs={f.name:sha(f) for f in (log,zipped)}),indent=2)+'\n')
    rec,path=verify(target)
    if rec['inputs']!=inputs:
        raise ValueError('changed stream')
    return table(gzip.decompress((path/'counts.gz').read_bytes()))


def simulate(hist,models,name):
    for f,model in enumerate(models):
        for k in range(1,6):
            n=hits=mass=raw=diff=0
            for (c,idx,j),(z,o) in hist.items():
                if f!=c or idx!=k:continue
                n+=z+o
                hits+=o
                mass+=(2*j+1)*(z+o)
                def delta(m):
                    row=project(m[k-1],j)
                    return z*(PRICE[row][0]-PRICE[j][0])+o*(PRICE[row][1]-PRICE[j][1])
                raw+=delta(model['masses'])
                diff+=delta(model['pools'])
            yield dict(name=name,family=LABEL[f],code=k,events=n,hits=hits,p1024=mass,
                       unrestricted_q15=raw,pooled_q15=diff)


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
    dev={n:collect(n) for n in TRAIN}
    models=[fit(dev.values(),f,5) for f in range(3)]
    rows=[];identities={};loo=[]
    for name in a.names:
        h=collect(name)
        identities[name]=sha(WORK/'data'/name/'ok.json')
        samples=list(simulate(h,models,name))
        rows.extend(samples)
        print(name,[(k,round(sum(t['pooled_q15'] for t in samples if t['family']==k)/32768,3)) for k in LABEL],flush=True)
        if name in TRAIN:
            other=[v for key,v in dev.items() if key!=name]
            loo.extend(simulate(h,[fit(other,f,5) for f in range(3)],name))
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'counts.csv',rows)
    if loo:
        write_csv(a.out/'omit.csv',loo)
    publish_text(a.out/'identity.json',json.dumps(dict(models=models,training=TRAIN,inputs=identities),indent=2)+'\n')


if __name__=='__main__':
    main()
