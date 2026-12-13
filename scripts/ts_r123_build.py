#!/usr/bin/env python3
"""Observe only already-coded luma peaks when the separate chroma tree reaches an explicit R122 support bin."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror

WORK=ROOT/'runs/ts_r123/survival'


def patch(src,trace):
    include='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,include,include+'\n'+trace+r'''
#include "CommonLib/UnitTools.h"
namespace TsR123
{
struct Predictor
{
  struct Cell { uint64_t w=0, a=0, b=0; };
  std::array<std::array<Cell,11>,3> stats{};
  unsigned slopes[3][2]{};
  int poc=-1;
  Predictor()
  {
    const char *name=std::getenv("HHI_R118_TABLE");
    CHECK(!name || !*name,"missing cross-channel parameters");
    std::ifstream in(name);
    for (auto &pair:slopes) for (auto &p:pair)
      CHECK(!(in>>p) || p>(1u<<24),"bad cross-channel parameters");
    std::string tail;
    CHECK(in>>tail,"trailing parameters");
  }
  template<class F>
  unsigned observe(Ctx &ctx,unsigned id,const CompArea &area,BdpcmMode bd,F read)
  {
    const auto &stream=TsTemporal::active;
    const auto &unit=stream.support;
    CHECK(!stream.current || stream.cs->sps->m_tsRaVersion!=122,"R122 required");
    if(unit.offset!=10 || !unit.limit || isLuma(area.compID) || bd!=BdpcmMode::NONE ||
       area.width>unit.limit || area.height>unit.limit || !CS::isDualITree(*stream.cs)) return read();
    const auto r=stream.sites(area);
    const unsigned n=r.size();
    if(!n) return read();
    const auto &pic=*stream.current;
    if(pic.poc!=poc){poc=pic.poc;stats={};}
    const unsigned g=unit.slot(area.compID)-11;
    const unsigned k=floorLog2(area.width)+floorLog2(area.height);
    CHECK(n>256 || g>=3 || k>10,"survival shape outside profile");
    unsigned a=0,b=0;
    for(unsigned y=r.y;y<r.Y;++y)
    {
      const auto *p=pic.level.data()+y*pic.stride+r.x;
      for(unsigned x=r.x;x<r.X;++x)
      {
        const unsigned l=*p++ & 3;
        a+=l>0;
        b+=l>1;
      }
    }
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    const unsigned j=TsTemporal::arithmeticRow(id,m.state_est());
    const unsigned v=(2*j+1)*(1023-2*j);
    const unsigned first=(256*a+n/2)/n,second=(256*b+n/2)/n;
    auto &s=stats[g][k];
    if(s.w>=(UINT64_C(1)<<49)) s={};
    s.w+=v; s.a+=v*first; s.b+=v*second;
    const int dx=int(first)-int((s.a+s.w/2)/s.w);
    const int dz=int(second)-int((s.b+s.w/2)/s.w);
    const int64_t d=int64_t(slopes[g][0])*dx+int64_t(slopes[g][1])*dz;
    constexpr uint64_t u=UINT64_C(1)<<22;
    const unsigned q=TsBracketOdds::project(j,{u+(d>0?uint64_t(d):0),u+(d<0?uint64_t(-d):0)});
    TsWire::trace.offer(28,id,j*64+32,q*64+32);
    const unsigned bit=read();
    const auto delta=TsTemporal::Price::at(q,bit)-TsTemporal::Price::at(j,bit);
    std::fprintf(stderr,"R123 %d %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %llu %llu %llu",
       poc,unsigned(area.compID),unit.seen,unsigned(area.x),unsigned(area.y),unsigned(area.width),
       unsigned(area.height),pic.width,pic.height,r.x,r.y,r.X,r.Y,n,a,b,
       (unsigned long long)s.w,(unsigned long long)s.a,(unsigned long long)s.b);
    for(unsigned y=r.y;y<r.Y;++y)
      for(unsigned x=r.x;x<r.X;++x)
        std::fprintf(stderr," %u",unsigned(pic.level[y*pic.stride+x]));
    std::fprintf(stderr," %u %u %u %lld\n",j,bit,q,(long long)delta);
    return bit;
  }
};
inline thread_local Predictor predictor;
}
''')
    token='TsTemporal::supportBin(getCtx(), id, area, bdpcmMode, [&]() { return m_binDecoder.decodeBin(id); });'
    return insert_once(src,token,'''TsTemporal::supportBin(getCtx(), id, area, bdpcmMode, [&]() {
      return TsR123::predictor.observe(getCtx(),id,area,bdpcmMode,[&](){return m_binDecoder.decodeBin(id);});
    });''')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK)
    a=p.parse_args()
    dest=a.work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=patch,build=a.base.resolve())
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',Path(__file__),ROOT/'source/Lib/CommonLib/TsExposure.h',
            ROOT/'source/Lib/DecoderLib/CABACReader.cpp',ROOT/'source/Lib/CommonLib/TsTemporal.h']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
