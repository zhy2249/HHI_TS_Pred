#!/usr/bin/env python3
"""Price the registered R97 and R98 alternatives with unchanged R92 syntax and actual CABAC bytes."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from check_bugfix_anchor import check_log
from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_fit import TRAIN,PRICE
from ts_r85_mirror import assemble,compile_mirror
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r87_pool import fit,project
from ts_r92_gate import WORK as BASE
from ts_r93_exposure import collect
from ts_r98_transfer import projected,PREV,WORK


def maps():
    dev=[collect(n,PREV) for n in TRAIN]
    rows=[]
    for f in range(2):
        model=fit(dev,f,2)
        (a,b),(c,h)=model['masses']
        u=a*h;v=b*c
        rows.extend([[project(m,j) for j in range(512)] for m in model['pools']])
        rows.extend([[projected(u*u,v*v,j) for j in range(512)],[projected(v,u,j) for j in range(512)]])
    return rows


def offer(raw,trace):
    hook='#include "CommonLib/TsTemporal.h"'
    table=',\n'.join('{'+','.join(map(str,line))+'}' for line in maps())
    raw=insert_once(raw,hook,hook+'\n'+trace+'\nstatic constexpr uint16_t contrast[8][512]={\n'+table+'\n};')
    tag='const unsigned sigCtxId = cctx.sigCtxIdAbs(nextSigPos, coeff, state);'
    return insert_once(raw,tag,tag+r"""
      if (!cctx.nstIdx() && (blkPos==0 || blkPos==1 || unsigned(blkPos)==cctx.width()))
      {
        static const unsigned mode=[](){
          const char *v=std::getenv("HHI_R98_MODE");
          CHECK(!v || (v[0]!='0' && v[0]!='1') || v[1], "R98 requires a binary diagnostic mode");
          return unsigned(v[0]-'0');
        }();
        const unsigned c=cctx.compID()==COMP_Y?0:4;
        const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(getCtx())[sigCtxId];
        unsigned j=TsTemporal::arithmeticRow(sigCtxId,m.state_est());
        unsigned q=contrast[c+2*mode+unsigned(blkPos!=0)][j];
        if(q!=j)TsWire::trace.offer(28,sigCtxId,j*64+32,q*64+32);
      }""")


def measure(name,tables,mode,work=WORK):
    if mode not in (0,1):
        raise ValueError('R98 requires either the raw or the centered contrast')
    _,folder=verify(BASE/'wire'/name)
    _,_,sig,pics,rd=paired(name,'r82')
    exe=work/'mirror/DecoderApp'
    if load(exe.parent/'identity.json')[str(exe)]!=sha(exe):
        raise ValueError('wrong observer')
    stream=folder/'r92.bin'
    score=0
    for (family,k,j),(z,o) in collect(name,PREV).items():
        if k==0:continue
        q=tables[family*4+mode*2+k-1][j]
        score+=z*(PRICE[q][0]-PRICE[j][0])+o*(PRICE[q][1]-PRICE[j][1])
    with tempfile.TemporaryDirectory(dir=work) as td:
        path=Path(td)
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        with (path/'read.log').open('xb') as lg,(path/'trace.log').open('xb') as trace:
            subprocess.run([str(exe),'-b',str(stream)],env=dict(env,TS_WIRE_DIR=str(path),HHI_R98_MODE=str(mode)),
                stdout=lg,stderr=trace,check=True,timeout=300,cwd=ROOT)
        if check_log(path/'read.log',sig['frames'],True,True)[0]!=pics:
            raise ValueError('changed trajectory')
        tally=sum((1 if x[1] else -1)*x[5] for x in (list(map(int,t.split()[1:]))
                    for t in (path/'trace.log').read_text().splitlines() if t.startswith('R78_P ')))
        blob,units=assemble(stream,path,rd,version=None)
        delta={k:sum(r[k] for r in units) for k in ('interval_q15','renorm','flush','escape','total')}
        if score!=tally or 8*(len(blob)-stream.stat().st_size)!=delta['total']:
            raise ValueError('different fractional or physical price')
        return dict(name=name,mode=97+mode,q15=score,**delta)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--build',action='store_true')
    p.add_argument('--work',type=Path,default=WORK)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    work=a.work.resolve()
    if a.build:
        if (work/'mirror').exists(): raise FileExistsError('existing diagnostic')
        compile_mirror(work/'mirror',suffix_offer=offer,build=ROOT/'build/r95')
    tables=maps();rows=[]
    for n in a.names:
        both=[measure(n,tables,i,work) for i in (0,1)]
        rows.extend(both)
        print(n,[(v['mode'],round(v['q15']/32768,2),v['total']) for v in both],flush=True)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'costs.csv',rows)
    publish_text(a.out/'identity.json',json.dumps(dict(training=TRAIN,observer=sha(work/'mirror/DecoderApp'),
        scope='fixed R92 header diagnostic; no production syntax assigned',
        inputs={n:sha(BASE/'wire'/n/'ok.json') for n in a.names}),indent=2)+'\n')
