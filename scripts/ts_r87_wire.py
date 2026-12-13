#!/usr/bin/env python3
"""Repack only explicit TS first-significance bins and verify the unmodified R86 branch exactly."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text,sync_files
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_fit import PRICE
from ts_r85_mirror import assemble,compile_mirror
from ts_r85_point import load,verify
from ts_r85_probe import AREA
from ts_r85_verify import paired
from ts_r86_probe import WORK as R86
from ts_r87_pool import counts,project
from ts_r87_probe import WORK

FIT=ROOT/'docs/experiments/results/r87_suffix/fit/identity.json'


def offer(src,trace):
    tag='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,tag,tag+'\n'+trace+'#include "CommonLib/TsSuffixOdds.h"\n')
    tag='const unsigned sigCtxId = cctx.sigCtxIdAbsTS(nextSigPos, coeff);'
    return insert_once(src,tag,tag+"""
      if (numNonZero==0 && minSubPos>nextSigPos && minSubPos-nextSigPos<=15 &&
          cctx.remRegBins-4>=minSubPos-nextSigPos)
      {
        const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(getCtx())[sigCtxId];
        unsigned j=TsTemporal::arithmeticRow(sigCtxId,m.state_est());
        unsigned q=TsSuffixOdds::rows[minSubPos-nextSigPos-1][j];
        if(q!=j)TsWire::trace.offer(28,sigCtxId,64*j+32,64*q+32);
      }""")


def recode(name, group=None):
    origin,_,sig,expected,rd=paired(name,'r82')
    version,prior,work,source=(89,87,group['work'],WORK) if group else (87,86,WORK,R86)
    b,wire=verify(source/'wire'/name)
    dec,_=verify(source/'wire'/name/'received')
    if dec['inputs']['source' if group else 'r86']!=sha(source/'wire'/name/'ok.json'):
        raise ValueError('upstream receipt mismatch')
    exe=work/'mirror/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:
        raise ValueError('wrong arithmetic reader')
    src=wire/f'r{prior}.bin'
    dest=work/'wire'/name
    dest.mkdir(exist_ok=True,parents=True)
    signature={f'sps{prior}':sha(src),'probabilities':sha(group['model'] if group else FIT),
               'mirror':sha(exe),'counts':sha(work/('data' if group else 'hist')/name/'ok.json')}
    if (dest/'ok.json').exists():
        if verify(dest)[0]['inputs']!=signature:
            raise ValueError('different entropy inputs')
        return
    out=Path(tempfile.mkdtemp(prefix='entropy_',dir=dest))
    hist=group['counts'] if group else counts(name)
    mass=group['pools'] if group else load(FIT)['models'][0]['pools']
    predicted=0
    for (f,k,j),(z,o) in hist.items():
        if f==0 and k>0:
            q=project(mass[k-1],j)
            predicted+=z*(PRICE[q][0]-PRICE[j][0])+o*(PRICE[q][1]-PRICE[j][1])
    with tempfile.TemporaryDirectory(dir=out) as folder:
        tmp=Path(folder)
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        with (out/'decode.log').open('xb') as lg,(tmp/'trace.log').open('xb') as tr:
            subprocess.run([str(exe),'-b',str(src)],env=dict(env,TS_WIRE_DIR=str(tmp)),
                           stdout=lg,stderr=tr,check=True,timeout=270)
        if check_log(out/'decode.log',sig['frames'],True,True)[0]!=expected:
            raise ValueError('mirror changed pixels')
        payload,units=assemble(src,tmp,rd,version)
        trace=(tmp/'trace.log').read_text()
        prices=[list(map(int,line.split()[1:])) for line in trace.splitlines() if line.startswith('R78_P ')]
        with (wire/'pictures.csv').open() as fp:
            old={int(t['poc']):int(t['base_bits'])+int(t['total']) for t in csv.DictReader(fp)}
        for u in units:
            rows=[x for x in prices if x[0]==u['index']]
            u['base_bits']=old[u['poc']]
            u['frac_q15']=sum((1 if x[1] else -1)*x[5] for x in rows)
            if sum((1 if x[1] else -1)*x[6] for x in rows)!=u['interval_q15']:
                raise ValueError('accounting does not telescope')
        delta={k:sum(x[k] for x in units) for k in ('frac_q15','interval_q15','renorm','flush','escape','sps','total')}
        if delta['frac_q15']!=predicted:
            raise ValueError(f'bins and histogram disagree: {delta} vs {predicted}')
        (out/f'r{version}.bin').write_bytes(payload)
        write_csv(out/'pictures.csv',units)
        publish_text(out/'trace.log',trace)
    files=[out/k for k in (f'r{version}.bin','pictures.csv','trace.log','decode.log')]
    sync_files(files)
    rec=dict(inputs=signature,attempt=out.name,outputs={f.name:sha(f) for f in files},delta=delta,
             bytes=len(payload),delta82=8*(len(payload)-origin['file_bytes']))
    publish_text(dest/'ok.json',json.dumps(rec,indent=2)+'\n')
    print(name,delta,'vs R82',rec['delta82'],flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('names',nargs='*')
    a=p.parse_args()
    if a.build:
        if (WORK/'mirror').exists():
            raise FileExistsError(WORK/'mirror')
        compile_mirror(WORK/'mirror',suffix_offer=offer)
    for name in a.names:
        recode(name)
