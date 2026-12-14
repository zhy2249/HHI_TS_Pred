#!/usr/bin/env python3
"""Record interior left/top strength as available at each R123 explicit TS-eligible CBF."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha,git
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror

WORK=ROOT/'runs/ts_r125/neighbour'


def patch(src,trace):
    include='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,include,include+'\n'+trace+r'''
namespace TsR125
{
struct Table
{
  uint16_t rows[14][6][512];
  Table()
  {
    const char *name=std::getenv("HHI_R118_TABLE");
    CHECK(!name || !*name,"missing neighbour table");
    std::ifstream in(name);
    for (auto &mode:rows) for (auto &group:mode) for (auto &p:group)
      CHECK(!(in>>p) || p>=512,"bad neighbour row");
    std::string tail;
    CHECK(in>>tail,"trailing values");
  }
};
template<class F>
unsigned observe(Ctx &ctx,unsigned id,const CompArea &area,BdpcmMode bd,F read)
{
  const auto &stream=TsTemporal::active;
  const auto &unit=stream.support;
  CHECK(!stream.current || stream.cs->sps->m_tsRaVersion!=123,"R123 required");
  if(!unit.limit || bd!=BdpcmMode::NONE || area.width>unit.limit || area.height>unit.limit)
    return read();
  const unsigned c=area.compID, g=unit.slot(c);
  const auto &pic=*stream.current;
  const auto r=stream.sites(area);
  const unsigned mask=c?60:3, large=c?40:2;
  const bool interior=r.size() && r.x && r.y;
  const unsigned l=interior?pic.level[r.y*pic.stride+r.x-1]:0;
  const unsigned t=interior?pic.level[(r.y-1)*pic.stride+r.x]:0;
  const unsigned k=unsigned((l&mask)!=0)+unsigned((t&mask)!=0);
  const unsigned h=unsigned((l&large)!=0)+unsigned((t&large)!=0);
  const unsigned slot=k==0?0:k==1?1+h:3+h;
  const unsigned prev=TsCausalGate::evidence(pic,r,c==0?1:2);
  CHECK(g>=14 || h>k || slot>=6 || (interior && prev!=5-2*k),"neighbour identity");
  const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
  const unsigned j=TsTemporal::arithmeticRow(id,m.state_est());
  static const Table tab;
  const unsigned q=tab.rows[g][slot][j];
  TsWire::trace.offer(28,id,j*64+32,q*64+32);
  const unsigned bit=read();
  const auto delta=TsTemporal::Price::at(q,bit)-TsTemporal::Price::at(j,bit);
  std::fprintf(stderr,"R125 %d %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %lld\n",
      pic.poc,c,unit.seen,g,unsigned(area.x),unsigned(area.y),unsigned(area.width),unsigned(area.height),
      pic.width,pic.height,r.x,r.y,r.X,r.Y,l,t,k,h,slot,prev,j,bit,q,(long long)delta);
  return bit;
}
}
''')
    hook='TsTemporal::supportBin(getCtx(), id, area, bdpcmMode, [&]() { return m_binDecoder.decodeBin(id); });'
    return insert_once(src,hook,'''TsTemporal::supportBin(getCtx(), id, area, bdpcmMode, [&]() {
      return TsR125::observe(getCtx(),id,area,bdpcmMode,[&](){return m_binDecoder.decodeBin(id);});
    });''')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK)
    a=p.parse_args()
    dest=a.work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    if git('rev-parse','HEAD:source')!=git('rev-parse','7f2c179:source') or git('status','--porcelain','--','source'):
        raise ValueError('R123 sources required')
    compile_mirror(dest,suffix_offer=patch,build=a.base.resolve())
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',Path(__file__),ROOT/'source/Lib/CommonLib/TsExposure.h',
            ROOT/'source/Lib/DecoderLib/CABACReader.cpp',ROOT/'source/Lib/CommonLib/TsTemporal.h']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
