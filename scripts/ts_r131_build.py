#!/usr/bin/env python3
"""Measure endpoint scale immediately after the deployed R126 skip decision and before the true bin."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha,git
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror

WORK=ROOT/'runs/ts_r131/scale'


def patch(src,trace):
    token='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,token,token+'\n'+trace+r'''
namespace TsR131
{
struct Observer
{
  struct Center { uint64_t weight=0,moment=0; };
  std::array<Center,7> cells{};
  std::array<int,7> slopes{};
  unsigned rows[11][512];
  int poc=-1;
  Observer()
  {
    const char *path=std::getenv("HHI_R118_TABLE");
    CHECK(!path || !*path,"missing scale model");
    std::ifstream file(path);
    for(auto &k:slopes) CHECK(!(file>>k) || k<0 || k>(1<<24),"invalid exposure slope");
    for(auto &band:rows) for(auto &row:band) CHECK(!(file>>row) || row>=512,"invalid exposure row");
    std::string end;
    CHECK(file>>end,"trailing scale values");
  }
  template<class F>
  unsigned observe(Ctx &ctx, unsigned id,const CompArea &a,F read)
  {
    const auto &s=TsTemporal::active;
    CHECK(!s.current || !s.current->online || s.cs->sps->m_tsRaVersion!=126,"wrong skip profile");
    const int current=s.current->poc;
    if(poc!=current){poc=current;cells={};}
    const auto r=s.sites(a);
    const unsigned n=r.size();
    CHECK(!n || n>1024,"unsupported footprint");
    const auto &br=s.bracket;
    unsigned g=7,dist=0,lp=0,rp=0;
    if(br.right)
    {
      CHECK(!br.left || int64_t(current)-br.left->poc!=int64_t(br.right->poc)-current,"invalid reference spacing");
      dist=unsigned(current-br.left->poc);
      lp=TsBracketOdds::present(*br.left,r);
      rp=TsBracketOdds::present(*br.right,r);
      g=dist==1?2*lp+rp:4+lp+rp;
    }
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    const unsigned j=TsTemporal::arithmeticRow(id,m.state_est());
    const unsigned k=floorLog2(n);
    const unsigned b=(g==0 || g==4)?rows[k][j]:j;
    const unsigned q=g==7?b:TsExposure::shifted(cells[g],b,64*k,slopes[g]);
    const auto w=g==7?0:cells[g].weight;
    const auto h=g==7?0:cells[g].moment;
    TsWire::trace.offer(28,id,j*64+32,q*64+32);
    const unsigned y=read();
    const auto fee=TsTemporal::Price::at(q,y)-TsTemporal::Price::at(j,y);
    std::fprintf(stderr,"R131 %d %u %u %u %u %u %u %u %u %u %u %u %u %llu %llu %u %u %u %lld\n",
        current,unsigned(s.cs->slice->m_uiTLayer),id,r.x,r.y,r.X-r.x,r.Y-r.y,dist,lp,rp,g,k,b,
        (unsigned long long)w,(unsigned long long)h,j,y,q,(long long)fee);
    return y;
  }
};
inline thread_local Observer observer;
}
''')
    hook='[&](){return m_binDecoder.decodeBin(Ctx::SkipFlag(ctxId));}'
    if src.count(hook)!=2:raise ValueError('skip sites have changed')
    return src.replace(hook,'[&](){return TsR131::observer.observe(getCtx(),Ctx::SkipFlag(ctxId),cu.Y(),'+hook+');}')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK)
    a=p.parse_args()
    dest=a.work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    if git('rev-parse','HEAD:source')!=git('rev-parse','de2720b:source') or git('status','--porcelain','--','source'):
        raise ValueError('R126 required')
    compile_mirror(dest,suffix_offer=patch,build=a.base.resolve())
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',Path(__file__),ROOT/'source/Lib/CommonLib/TsBracketOdds.h',
            ROOT/'source/Lib/CommonLib/TsExposure.h',ROOT/'source/Lib/DecoderLib/CABACReader.cpp',
            ROOT/'source/Lib/CommonLib/TsTemporal.h']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
