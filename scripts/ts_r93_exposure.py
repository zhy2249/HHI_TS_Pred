#!/usr/bin/env python3
"""Check area calibration for explicit chroma flags against the exact R92 price."""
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
from ts_r85_fit import TRAIN
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r87_probe import table
from ts_r87_pool import fit,proof
from ts_r92_gate import WORK as R92

WORK=ROOT/'runs/ts_r93'
FAMILIES=('Cb','Cr_after_zero','Cr_after_one')


def patch(raw):
    token='#include "CommonLib/TsTemporal.h"'
    raw=insert_once(raw,token,token+f'\n#include "{ROOT}/scripts/ts_r87_observe.h"')
    token='[&](){return m_binDecoder.decodeBin(ctxSet(ctxId));}'
    return insert_once(raw,token,"""[&]() -> unsigned {
    const unsigned id=ctxSet(ctxId);
    if (area.compID==COMP_Y) return m_binDecoder.decodeBin(id);
    const unsigned which=area.compID==COMP_Cb?0u:1u+unsigned(prevCbf);
    const unsigned size=area.width*area.height;
    CHECK(!size || size>16384,"invalid chroma area");
    return TsR87::audit.bin(getCtx(),id,which,15-floorLog2(size),[&](){return m_binDecoder.decodeBin(id);});
  }""")


def make_reader(work=WORK,patch_fn=patch):
    base=ROOT/'build/r92';dst=work/'reader'
    if dst.exists():raise FileExistsError(dst)
    build(ROOT,base,dst,patch_fn)
    files=[dst/'CABACReader.cpp',dst/'Reader.o',dst/'DecoderApp',base/'lib/libDecoderLib.a',ROOT/'scripts/ts_r87_observe.h']
    sync_files(files[:3])
    publish_text(dst/'identity.json',json.dumps({p.name:sha(p) for p in files},indent=2)+'\n')


def collect(name,work=WORK):
    m,base=verify(R92/'wire'/name)
    rx,_=verify(base.parent/'received')
    _,_,sig,expected,rd=paired(name,'r82')
    if rx['inputs']['wire']!=sha(base.parent/'ok.json'):
        raise ValueError('R92 not received')
    exe=work/'reader/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')['DecoderApp']:
        raise ValueError('observer changed')
    inputs=dict(stream=sha(base/'r92.bin'),source=sha(base.parent/'ok.json'),observer=sha(exe))
    dest=work/'validated'/name
    dest.mkdir(parents=True,exist_ok=True)
    if not (dest/'ok.json').exists():
        out=Path(tempfile.mkdtemp(prefix='events_',dir=dest))
        text=out/'hist.txt'
        log=out/'decode.log'
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        with log.open('xb') as f:
            subprocess.run([str(exe),'-b',str(base/'r92.bin')],cwd=ROOT,env=dict(env,HHI_R87_OUTPUT=str(text)),
                           check=True,stdout=f,stderr=f,timeout=300)
        if check_log(log,sig['frames'],True,True)[0]!=expected:
            raise ValueError('reconstruction mismatch')
        blob=text.read_bytes()
        zipped=out/'bins.gz'
        zipped.write_bytes(gzip.compress(blob,compresslevel=3,mtime=0))
        if table(gzip.decompress(zipped.read_bytes()))!=table(blob):
            raise ValueError('damaged histogram')
        files=[zipped,log]
        sync_files(files)
        text.unlink()
        rec=dict(inputs=inputs,attempt=out.name,outputs={p.name:sha(p) for p in files})
        prior=work/'audit'/name
        if (prior/'ok.json').exists():
            old,path=verify(prior)
            rec['recovered_counts_match']=(old['inputs']['stream']==inputs['stream'] and
                 table(gzip.decompress((path/'bins.gz').read_bytes()))==table(blob))
        publish_text(dest/'ok.json',json.dumps(rec,indent=2)+'\n')
    item,out=verify(dest)
    if item['inputs']!=inputs:raise ValueError('different input')
    return table(gzip.decompress((out/'bins.gz').read_bytes()))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build',action='store_true')
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('names',nargs='+')
    args=parser.parse_args()
    if args.build:make_reader()
    dev={n:collect(n) for n in TRAIN}
    tests={n:collect(n) for n in args.names if n not in TRAIN}
    models=[fit(dev.values(),f) for f in range(3)]
    rows=[];certs=[];omit=[]
    for i,model in enumerate(models):
        for batch,train in ((dev,True),(tests,False)):
            if not batch:continue
            points,check=proof(i,model,batch,train)
            for row in [*points,check]:row['family']=FAMILIES[i]
            certs.append(dict(**check,fit=train))
            rows.extend(points)
        for k,name in enumerate(TRAIN):
            reduced=fit([dev[TRAIN[1-k]]],i)
            points,check=proof(i,reduced,{name:dev[name]},False)
            for row in [*points,check]:row['family']=FAMILIES[i]
            certs.append(dict(**check,omitted=name))
            omit.extend(points)
    for name in (*dev,*tests):
        print(name,[round(r['pooled_delta_q15']/32768,2) for r in rows if r['name']==name],flush=True)
    args.out.mkdir(exist_ok=True,parents=True)
    write_csv(args.out/'points.csv',rows)
    write_csv(args.out/'omit.csv',omit)
    ids={n:sha(WORK/'validated'/n/'ok.json') for n in (*dev,*tests)}
    publish_text(args.out/'identity.json',json.dumps(dict(training=TRAIN,models=models,checks=certs,inputs=ids,
        scope='R92 explicit chroma CBF Q15, no new syntax'),indent=2)+'\n')


if __name__=='__main__':
    main()
