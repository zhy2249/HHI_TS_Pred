#!/usr/bin/env python3
"""Collect support decisions before the TS flag, when no coefficient or joint mode is visible."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r118_build import patch as selection

WORK=ROOT/'runs/ts_r120/root'


def patch(src,trace):
    # Reuse the checked table reader. Remove the unrelated transform-skip probe.
    include='#include "CommonLib/TsTemporal.h"'
    table=selection(src,trace).split('namespace TsR118\n{\n',1)[1].split('template<class Read>',1)[0]
    src=insert_once(src,include,include+'\n'+trace+'\n#include "CommonLib/UnitTools.h"\nnamespace TsR120\n{\n'+table+r'''
struct Point
{
  const TransformUnit *tu=nullptr;
  unsigned prior=0;
  unsigned serial=0;
  void start(const TransformUnit &unit) {tu=&unit; prior=0; ++serial;}

  template<class Read>
  unsigned bin(const Ctx &ctx,unsigned id,const CompArea &a,unsigned depth,bool prev,BdpcmMode bdpcm,Read read)
  {
    CHECK(!tu || !TsTemporal::active.current || tu->cs->sps->m_tsRaVersion!=114,"R114 trajectory required");
    const CodingUnit &cu=*tu->cu;
    const unsigned c=a.compID,ip=CU::isIntra(cu),si=cu.slice->isIntra();
    const unsigned limit=tu->cs->sps->m_log2MaxTransformSkipBlockSize;
    const unsigned enabled=tu->cs->sps->m_transformSkipEnabledFlag;
    const unsigned sbt=cu.sbtInfo!=0,bd=bdpcm!=BdpcmMode::NONE;
    const unsigned ci=bd?(c==2?2:1):unsigned(c==2 && prev);
    CHECK(c>=3 || a.width!=tu->blocks[c].width || a.height!=tu->blocks[c].height ||
          id!=Ctx::QtCbf[c](ci) || depth!=tu->depth || (c==1 && prior) ||
          prev!=(c==2 && prior) || (c==0 && !ip && !depth && !prior) ||
          (!ip && !cu.rootCbf),"inconsistent root or component order");
    const bool active=!si && !depth && TU::isTSAllowed(*tu,a.compID) && !bd;
    const unsigned f=ip?0:1;
    const unsigned k=!active?0:c==0?1+prior:c==1?3:4+prior;
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    const unsigned j=TsTemporal::arithmeticRow(id,m.state_est());
    static const Table tab;
    const unsigned q=tab.rows[f][k][j];
    TsWire::trace.offer(28,id,64*j+32,64*q+32);
    const unsigned y=read();
    const auto fee=TsTemporal::Price::at(q,y)-TsTemporal::Price::at(j,y);
    std::fprintf(stderr,"R120 %d %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %lld\n",
          TsTemporal::active.current->poc,serial,c,depth,unsigned(a.width),unsigned(a.height),limit,
          enabled,sbt,bd,ip,si,prior,unsigned(prev),ci,unsigned(cu.slice->m_uiTLayer),
          ip?0:unsigned(cu.mergeFlag),f,k,j,y,q,(long long)fee);
    if(c) prior|=y;
    return y;
  }
};
static thread_local Point point;
}
''')
    token='void CABACReader::transform_unit_last(TransformUnit &tu, CUCtx &cuCtx, Partitioner &partitioner)\n{'
    src=insert_once(src,token,token+'\n  TsR120::point.start(tu);')
    lam='[&](){return m_binDecoder.decodeBin(ctxSet(ctxId));}'
    return insert_once(src,lam,'[&](){return TsR120::point.bin(getCtx(),ctxSet(ctxId),area,depth,prevCbf,bdpcmMode,'+lam+');}')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    dest=p.parse_args().work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=patch,build=ROOT/'build/r114')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',Path(__file__),ROOT/'scripts/ts_r118_build.py',
            ROOT/'source/Lib/CommonLib/UnitTools.cpp',ROOT/'source/Lib/DecoderLib/CABACReader.cpp']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
