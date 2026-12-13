#!/usr/bin/env python3
"""Instrument the explicit transform-skip flag on top of frozen R114 arithmetic, leaving the active decoder unchanged."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror

WORK=ROOT/'runs/ts_r118/ordered'


def patch(src,trace):
    include='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,include,include+'\n'+trace+r"""
#include "CommonLib/UnitTools.h"
namespace TsR118
{
struct Table
{
  unsigned rows[2][11][512];
  Table()
  {
    const char *name=std::getenv("HHI_R118_TABLE");
    CHECK(!name || !*name,"missing selection table");
    std::ifstream in(name);
    for (auto &channel : rows) for (auto &level : channel) for (auto &p : level)
      CHECK(!(in>>p) || p>=512,"invalid selection table");
    std::string tail;
    CHECK(in>>tail,"trailing selection values");
  }
};

template<class Read>
unsigned flag(const TransformUnit &tu, CompID c, const Ctx &ctx, unsigned id, Read read)
{
  const CodingUnit &cu=*tu.cu;
  const auto &a=tu.blocks[c];
  const unsigned w=a.width,h=a.height;
  const unsigned family=isLuma(c)?0:1;
  const unsigned maxLog=tu.cs->sps->m_log2MaxTransformSkipBlockSize;
  const unsigned enabled=unsigned(tu.cs->sps->m_transformSkipEnabledFlag);
  const unsigned sbt=unsigned(cu.sbtInfo!=0),bdpcm=unsigned(cu.getBdpcmMode(c)!=BdpcmMode::NONE);
  const unsigned nonempty=unsigned(tu.cbf[c]!=0);
  CHECK(!TsTemporal::active.current || tu.cs->sps->m_tsRaVersion!=114 ||
        id!=Ctx::TransformSkipFlag(family) || !w || !h || (w&(w-1)) || (h&(h-1)) ||
        w>32 || h>32 || !enabled || !nonempty || sbt || bdpcm || !TU::isTSAllowed(tu,c) ||
        (c==COMP_Cr && tu.jointCbCr==3),"invalid selection domain");
  const unsigned lw=floorLog2(w),lh=floorLog2(h);
  const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
  const unsigned j=TsTemporal::arithmeticRow(id,m.state_est());
  static const Table tab;
  const unsigned q=tab.rows[family][lw+lh][j];
  TsWire::trace.offer(28,id,64*j+32,64*q+32);
  const unsigned y=read();
  const int64_t delta=TsTemporal::Price::at(q,y)-TsTemporal::Price::at(j,y);
  std::fprintf(stderr,"R118 %d %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %lld\n",
          TsTemporal::active.current->poc,unsigned(c),unsigned(tu.jointCbCr),w,h,lw,lh,maxLog,
          enabled,nonempty,sbt,bdpcm,family,unsigned(CU::isIntra(cu)),unsigned(cu.slice->isIntra()),
          unsigned(cu.slice->m_tsResidualCodingDisabledFlag),j,y,q,(long long)delta);
  return y;
}
}
""")
    return insert_once(src,'    tsFlag = m_binDecoder.decodeBin(Ctx::TransformSkipFlag(ctxIdx)) != 0;',
        '''    tsFlag = TsR118::flag(tu,compID,getCtx(),Ctx::TransformSkipFlag(ctxIdx),
        [&](){return m_binDecoder.decodeBin(Ctx::TransformSkipFlag(ctxIdx));}) != 0;''')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    dest=p.parse_args().work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=patch,build=ROOT/'build/r114')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',Path(__file__),ROOT/'lean/TSPred/TSSelection.lean',
            ROOT/'source/Lib/CommonLib/UnitTools.cpp',ROOT/'source/Lib/DecoderLib/CABACReader.cpp']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
