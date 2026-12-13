#!/usr/bin/env python3
"""Check the causal CBF posterior on R89 streams and optionally emit the SPS-92 arithmetic replay."""
import argparse
import csv
from collections import Counter
import json
import os
from pathlib import Path
import re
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
from ts_r85_verify import paired
from ts_r89_wire import receive
from ts_r89_probe import WORK as R89

WORK=ROOT/'runs/ts_r92'
FIXED=ROOT/'docs/experiments/results/r91_edges/first/identity.json'


def masses():
    return [pair for model in load(FIXED)['models'] for pair in model['pools']]


def offer(raw,trace):
    anchor='#include "CommonLib/TsTemporal.h"'
    code=trace+r"""
namespace TsR92
{
constexpr TsBracketOdds::Mass models[] = {""" + ','.join('{'+str(u)+','+str(v)+'}' for u,v in masses())+r"""};
struct Estimate
{
  int poc=-1;
  int64_t score[3]{};
  FILE *fp=nullptr;
  ~Estimate() { if (fp) std::fclose(fp); }

  template<class Read>
  unsigned eval(const Ctx &ctx,unsigned id,const CompArea &area,unsigned f,Read read)
  {
    const auto &s=TsTemporal::active;
    const auto &h=*s.current;
    if(h.poc!=poc)
    {
      poc=h.poc;
      for(auto &v:score)v=0;
    }
    const auto r=s.sites(area);
    const unsigned mask=f==0?63:f==1?3:60;
    unsigned left=r.size() && r.x?h.level.at(r.y*h.stride+r.x-1):64;
    unsigned top=r.size() && r.y?h.level.at((r.y-1)*h.stride+r.x):64;
    const auto vote=[&](unsigned v){return v==64?0:v&mask?1:-1;};
    const unsigned k=left==64 && top==64?0:3-vote(left)-vote(top);
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    const unsigned base=TsTemporal::arithmeticRow(id,m.state_est());
    const unsigned child=k?TsBracketOdds::project(base,models[f*5+k-1]):base;
    const unsigned row=TsTemporalOnline::combine(base,child,score[f]);
    if(row!=base)TsWire::trace.offer(28,id,base*64+32,row*64+32);
    const unsigned bit=read();
    score[f]=TsTemporalEvidence::advance(score[f],TsTemporal::Price::at(base,bit)-TsTemporal::Price::at(child,bit));
    if(!fp)fp=std::fopen(std::getenv("HHI_R92_LOG"),"wx");
    CHECK(!fp,"could not open CBF witness");
    std::fprintf(fp,"3 %d %u %u %u %u %u %u %u %u\n",poc,f,left,top,k,base,child,row,bit);
    return bit;
  }
};
inline thread_local Estimate transfer;
}
"""
    raw=insert_once(raw,anchor,anchor+'\n'+code)
    for ctx,area,family in [('Ctx::QtRootCbf()','cu.Y()','0u'),('ctxSet(ctxId)','area','(area.compID==COMP_Y?1u:2u)')]:
        old='[&](){return m_binDecoder.decodeBin('+ctx+');}'
        new='[&](){return TsR92::transfer.eval(getCtx(),'+ctx+','+area+','+family+','+old+');}'
        raw=insert_once(raw,old,new)
    return raw


def measure(name,emit=False):
    receive(name)
    _,_,sig,pics,rd=paired(name,'r82')
    rec,wire=verify(R89/'wire'/name)
    exe=WORK/'mirror/DecoderApp'
    if sha(exe)!=load(exe.parent/'identity.json')[str(exe)]:
        raise ValueError('unregistered reader')
    with tempfile.TemporaryDirectory(dir=WORK) as td:
        tmp=Path(td)
        env={k:v for k,v in os.environ.items() if not k.startswith(('HHI_R','TS_','DMTCP_'))}
        events=tmp/'events'
        with (tmp/'decode.log').open('xb') as f,(tmp/'trace.log').open('xb') as err:
            subprocess.run([str(exe),'-b',str(wire/'r89.bin')],env=dict(env,TS_WIRE_DIR=str(tmp),HHI_R92_LOG=str(events)),
                stdout=f,stderr=err,cwd=ROOT,check=True,timeout=270)
        if check_log(tmp/'decode.log',sig['frames'],True,True)[0]!=pics:
            raise ValueError('pixel mismatch')
        mantissa=(ROOT/'source/Lib/CommonLib/TsTemporalEvidence.h').read_text().split('mantissa={',1)[1].split('};',1)[0]
        witness=tmp/'witness'
        groups=[Counter() for _ in range(3)]
        with witness.open('x') as f:
            for a,b in masses():print(0,a,b,file=f)
            for a,b in PRICE:print(1,a,b,file=f)
            print(2,*re.findall(r'\d+',mantissa),file=f)
            for line in events.read_text().splitlines():
                typ,poc,family,l,r,k,base,child,q,y=map(int,line.split())
                c=groups[family]
                c.update(events=1,changed=int(base!=q),static=PRICE[child][y]-PRICE[base][y],
                         adaptive=PRICE[q][y]-PRICE[base][y])
                print(line,file=f)
        n=sum(c['events'] for c in groups)
        diff=sum(c['adaptive'] for c in groups)
        status=subprocess.check_output(['lake','env','lean','--run','CheckCausalGate.lean',str(witness)],
                                       cwd=ROOT/'lean',text=True).strip()
        if status!=f'rows={n} Q15={diff}':
            raise ValueError(status)
        ticks=sum((1 if x[1] else -1)*x[5] for x in
                 (list(map(int,t.split()[1:])) for t in (tmp/'trace.log').read_text().splitlines()
                  if t.startswith('R78_P ')))
        payload,units=assemble(wire/'r89.bin',tmp,rd,version=92 if emit else None)
        if ticks!=diff or 8*(len(payload)-rec['bytes'])!=sum(r['total'] for r in units):
            raise ValueError('arithmetic charge mismatch')
        delta={k:sum(r[k] for r in units) for k in ('renorm','flush','escape','total')}
        if emit:
            result=WORK/'wire'/name
            result.mkdir(exist_ok=True,parents=True)
            inputs=dict(source=sha(wire/'r89.bin'),model=sha(FIXED),reader=sha(exe))
            if (result/'ok.json').is_file():
                old,folder=verify(result)
                if old['inputs']!=inputs or (folder/'r92.bin').read_bytes()!=payload:
                    raise ValueError('different signed R92 file')
            else:
                folder=Path(tempfile.mkdtemp(prefix='trial_',dir=result))
                with (wire/'pictures.csv').open() as fp:
                    paid={int(t['poc']):int(t['base_bits'])+int(t['total']) for t in csv.DictReader(fp)}
                for unit in units:
                    unit['base_bits']=paid[unit['poc']]
                write_csv(folder/'pictures.csv',units)
                (folder/'r92.bin').write_bytes(payload)
                files=[folder/'r92.bin',folder/'pictures.csv']
                sync_files(files)
                publish_text(result/'ok.json',json.dumps(dict(inputs=inputs,attempt=folder.name,
                             outputs={p.name:sha(p) for p in files},delta=delta,delta_q15=diff,
                             header=sum(u['sps'] for u in units)),indent=2)+'\n')
        print(name,[(round(c['static']/32768,2),round(c['adaptive']/32768,2)) for c in groups],delta['total'],flush=True)
        return ([dict(name=name,family=k,**c) for k,c in zip(('root','luma','chroma'),groups)],
                dict(name=name,delta_q15=diff,**delta),
                dict(check=status,witness=sha(witness),source=sha(wire/'r89.bin')))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('--emit',action='store_true')
    p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if a.build:
        if (WORK/'mirror').exists():
            raise FileExistsError('mirror exists')
        compile_mirror(WORK/'mirror',suffix_offer=offer,build=ROOT/'build/r89')
    details=[];totals=[];proof={}
    for name in a.names:
        rows,value,proof[name]=measure(name,a.emit)
        details.extend(rows);totals.append(value)
    a.out.mkdir(exist_ok=True,parents=True)
    write_csv(a.out/'components.csv',details)
    write_csv(a.out/'points.csv',totals)
    publish_text(a.out/'identity.json',json.dumps(dict(model=sha(FIXED),checks=proof,observer=sha(WORK/'mirror/DecoderApp'),
                 scope='R92 SPS and actual arithmetic' if a.emit else 'R89 fixed-header diagnostic only'),indent=2)+'\n')
