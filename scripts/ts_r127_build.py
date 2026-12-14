#!/usr/bin/env python3
"""Cross-check visible signs immediately before each TS gt1 bin with the eventual reconstructed sign and rank."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha,git
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror

WORK=ROOT/'runs/ts_r127/sign'


def patch(src,trace):
    include='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,include,include+'\n'+trace+r'''
namespace TsR127
{
struct Table
{
  uint16_t row[7][512];
  Table()
  {
    const char *path=std::getenv("HHI_R118_TABLE");
    CHECK(!path || !*path,"R127 table required");
    std::ifstream in(path);
    for (auto &key : row) for(auto &p:key)
      CHECK(!(in>>p) || p>=512,"R127 invalid entry");
    std::string tail;
    CHECK(in>>tail,"trailing values");
  }
};
struct Event
{
  unsigned x,y,prior,negative,key,j,gt,q,par,rank;
  int scan,partL,partT;
};
struct Group
{
  std::array<Event,16> seen{};
  unsigned count=0;

  static int direction(int v) {return (v>0)-(v<0);}

  template<class Read>
  unsigned observe(const Ctx &ctx,unsigned id,CoeffCodingContext &c,const TCoeff *coeff,
                   int scan,unsigned prior,int negative,Read read)
  {
    if(c.bdpcm()!=BdpcmMode::NONE) return read();
    CHECK(!TsTemporal::active.current || TsTemporal::active.cs->sps->m_tsRaVersion!=126 ||
          count>=16 || prior>2,"invalid R126 trace source");
    Event &e=seen[count++];
    e.scan=scan;
    e.x=c.posX(scan);e.y=c.posY(scan);
    const unsigned pos=c.blockPos(scan);
    e.partL=e.x?int(coeff[pos-1]):0;
    e.partT=e.y?int(coeff[pos-c.width()]):0;
    e.prior=prior;e.negative=unsigned(negative);
    const int t=direction(e.partL)+direction(e.partT);
    e.key=!t?0:2*prior+((t<0)==bool(negative)?1:2);
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    e.j=TsTemporal::arithmeticRow(id,m.state_est());
    static const Table table;
    e.q=table.row[e.key][e.j];
    TsWire::trace.offer(28,id,64*e.j+32,64*e.q+32);
    e.gt=read();
    return e.gt;
  }

  void beforeInverse(int scan,int value,int prediction,int protect)
  {
    for(unsigned i=0;i<count;++i)
    {
      auto &e=seen[i];
      if(e.scan!=scan)continue;
      CHECK(e.rank || value<=0 || prediction!=-1 || protect,"expected unprotected Current rank");
      e.rank=unsigned(value);
      return;
    }
  }

  void finish(CoeffCodingContext &c,const TCoeff *coeff)
  {
    for(unsigned i=0;i<count;++i)
    {
      const auto &e=seen[i];
      const unsigned pos=c.blockPos(e.scan);
      const int l=e.x?int(coeff[pos-1]):0, t=e.y?int(coeff[pos-c.width()]):0;
      const int x=int(coeff[pos]);
      const unsigned p=unsigned(std::max(std::abs(l),std::abs(t)));
      const unsigned a=unsigned(std::abs(x));
      CHECK(!a || !e.rank || e.rank!=(p==a?1:a+unsigned(a<p)) || e.gt!=unsigned(e.rank>1) ||
            e.par!=(e.gt?e.rank%2:0) || direction(e.partL)!=direction(l) ||
            direction(e.partT)!=direction(t) || e.negative!=unsigned(x<0),"noncausal neighbour or rank");
      const auto d=TsTemporal::Price::at(e.q,e.gt)-TsTemporal::Price::at(e.j,e.gt);
      std::fprintf(stderr,"R127 %u %d %u %u %u %u %d %d %d %d %d %u %u %u %u %u %u %u %u %lld\n",
           i,e.scan-c.minSubPos(),e.x,e.y,unsigned(c.log2CGWidth()),unsigned(c.log2CGHeight()),
           e.partL,e.partT,l,t,x,e.rank,e.prior,e.negative,e.par,e.key,e.j,e.gt,e.q,(long long)d);
    }
  }
};
}
''')
    tag='  TsTemporal::RankPrefix rankPrefix(cctx.bdpcm());'
    src=insert_once(src,tag,tag+'\n  TsR127::Group signProbe;')
    hook='[&]() { return m_binDecoder.decodeBin(gt1CtxId); });'
    src=insert_once(src,hook,'''[&]() { return signProbe.observe(getCtx(),gt1CtxId,cctx,coeff,nextSigPos,
                                        rankPrefix.group.prior,sign,[&](){return m_binDecoder.decodeBin(gt1CtxId);}); });''')
    tag='      rankPrefix.store(gt1Flag, parFlag);'
    src=insert_once(src,tag,tag+'\n      if(rankPrefix.enabled) signProbe.seen[signProbe.count-1].par=parFlag;')
    tag='        tcoeff = cctx.decDeriveModCoeff(rightPixel, belowPixel, tcoeff, prediction, protect);'
    src=insert_once(src,tag,'        signProbe.beforeInverse(scanPos,int(tcoeff),prediction,protect);\n'+tag)
    tag='  cctx.finishTsR14SyntaxCG(lastScanPosPass1,lastScanPosPass2);'
    return insert_once(src,tag,'  signProbe.finish(cctx,coeff);\n'+tag)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK)
    a=p.parse_args()
    dest=a.work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    if git('rev-parse','HEAD:source')!=git('rev-parse','de2720b:source') or git('status','--porcelain','--','source'):
        raise ValueError('expected R126')
    compile_mirror(dest,suffix_offer=patch,build=a.base.resolve())
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',Path(__file__),ROOT/'source/Lib/CommonLib/TsRankBounds.h',
            ROOT/'source/Lib/DecoderLib/CABACReader.cpp',ROOT/'source/Lib/CommonLib/TsTemporal.h']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
