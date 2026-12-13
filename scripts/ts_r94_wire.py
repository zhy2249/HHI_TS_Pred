#!/usr/bin/env python3
"""Diagnostic real arithmetic pricing on the fixed R92 stream, no published candidate bitstream."""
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
from ts_r85_fit import PRICE
from ts_r85_mirror import assemble,compile_mirror
from ts_r85_point import verify,load
from ts_r85_verify import paired
from ts_r92_gate import WORK as BASE
from ts_r94_ordered import read,WORK
from ts_r94_fit import matched,threshold


FIT=ROOT/'docs/experiments/results/r94_ordered/first/identity.json'


def offer(src,trace):
    tag='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,tag,tag+'\n'+trace)
    tag='[&](){return m_binDecoder.decodeBin(ctxSet(ctxId));}'
    return insert_once(src,tag,r"""[&]() -> unsigned {
        const unsigned id=ctxSet(ctxId);
        if (area.compID==COMP_Y) return m_binDecoder.decodeBin(id);
        const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(getCtx())[id];
        const unsigned base=TsTemporal::arithmeticRow(id,m.state_est());
        static std::ifstream rows(std::getenv("HHI_R94_ROWS"));
        unsigned poc,family,n,j,y,q;
        CHECK(!(rows>>poc>>family>>n>>j>>y>>q) || poc!=unsigned(TsTemporal::active.current->poc)
              || family!=(area.compID==COMP_Cb?0u:1u+unsigned(prevCbf))
              || n!=area.width*area.height || j!=base || q>=512,"unmatched CBF event");
        if(q!=base)TsWire::trace.offer(28,id,64*base+32,64*q+32);
        unsigned bit=m_binDecoder.decodeBin(id);
        CHECK(bit!=y,"different chroma symbol");
        return bit;
    }""")


def evaluate(name,kind):
    rec,folder=verify(BASE/'wire'/name)
    m,_,sig,expected,rd=paired(name,'r82')
    stream=folder/'r92.bin'
    exe=WORK/'mirror/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:
        raise ValueError('unregistered mirror')
    masses=load(FIT)['certs'][0]['mass']
    prices=0
    with tempfile.TemporaryDirectory(dir=WORK) as td:
        tmp=Path(td)
        sample=tmp/'rows'
        with sample.open('x') as f:
            for poc,family,(n,j,y),old in matched(read(name)):
                q=j
                if old and n!=old[0] and (kind=='both' or kind=='cb' and family==0 or kind=='cr' and family!=0):
                    a,b=masses[family]
                    a=max(a,b)
                    if n<old[0]:
                        a,b=b,a
                    q=threshold(a,b,j)
                print(poc,family,n,j,y,q,file=f)
                prices+=PRICE[q][y]-PRICE[j][y]
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R','DMTCP_'))}
        with (tmp/'read.log').open('xb') as f,(tmp/'trace.log').open('xb') as err:
            subprocess.run([str(exe),'-b',str(stream)],cwd=ROOT,stdout=f,stderr=err,
                env=dict(env,TS_WIRE_DIR=str(tmp),HHI_R94_ROWS=str(sample)),timeout=300,check=True)
        if check_log(tmp/'read.log',sig['frames'],True,True)[0]!=expected:
            raise ValueError('unmatched decoded sample')
        actual=sum((1 if x[1] else -1)*x[5] for x in
                   (list(map(int,t.split()[1:])) for t in (tmp/'trace.log').read_text().splitlines()
                    if t.startswith('R78_P ')))
        data,units=assemble(stream,tmp,rd,version=None)
        if prices!=actual or sum(x['total'] for x in units)!=8*(len(data)-stream.stat().st_size):
            raise ValueError('physical charge mismatch')
        delta={k:sum(x[k] for x in units) for k in ('renorm','flush','escape','total')}
        print(name,kind,round(prices/32768,2),delta['total'],flush=True)
        return dict(name=name,scope=kind,price_q15=prices,**delta)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('names',nargs='+')
    a=p.parse_args()
    if a.build:
        if (WORK/'mirror').exists():raise FileExistsError('mirror exists')
        compile_mirror(WORK/'mirror',suffix_offer=offer,build=ROOT/'build/r92')
    rows=[evaluate(n,k) for n in a.names for k in ('cb','cr','both')]
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'points.csv',rows)
    publish_text(a.out/'identity.json',json.dumps(dict(profile='R92 header unchanged; diagnostic only',
         model=sha(FIT),mirror=sha(WORK/'mirror/DecoderApp'),
         input={n:sha(BASE/'wire'/n/'ok.json') for n in a.names}),indent=2)+'\n')
