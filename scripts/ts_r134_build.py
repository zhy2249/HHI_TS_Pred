#!/usr/bin/env python3
"""Replay final R131 skip rows with a signed odds tilt indexed by two causal border masks and native context."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,git,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror

WORK=ROOT/'runs/ts_r134'


def patch(src,trace):
    tag='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,tag,tag+'\n'+trace+r'''
namespace TsR134
{
struct Borders
{
  int64_t delta[3][5][5]{};
  Borders()
  {
    const char *path=std::getenv("HHI_R118_TABLE");
    CHECK(!path || !*path,"missing border model");
    std::ifstream file(path);
    for(auto &a:delta)for(auto &b:a)for(auto &z:b)
      CHECK(!(file>>z) || z < -(INT64_C(1)<<34) || z > (INT64_C(1)<<34),"bad border tilt");
    std::string tail;
    CHECK(file>>tail,"trailing values");
  }
  template<class F> unsigned observe(Ctx &ctx,unsigned id,const CompArea &a,F read)
  {
    const auto &s=TsTemporal::active;
    CHECK(!s.current || !s.current->online || s.cs->sps->m_tsRaVersion!=131,"wrong active history");
    const auto &g=*s.current;
    const auto r=s.sites(a);
    const unsigned k=id-Ctx::SkipFlag.Offset;
    CHECK(!r.size() || k>2,"invalid skip cell");
    auto zero=[&](unsigned x,unsigned y){return int(!g.level.at(y*g.stride+x));};
    const int l=r.x?zero(r.x-1,r.y)+2*zero(r.x-1,r.Y-1):-1;
    const int t=r.y?zero(r.x,r.y-1)+2*zero(r.X-1,r.y-1):-1;
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    const unsigned j=TsTemporal::arithmeticRow(id,m.state_est());
    const int64_t d=delta[k][l+1][t+1];
    constexpr uint64_t u=UINT64_C(1)<<22;
    const unsigned q=d?TsBracketOdds::project(j,{u+(d>0?uint64_t(d):0),u+(d<0?uint64_t(-d):0)}):j;
    TsWire::trace.offer(28,id,j*64+32,q*64+32);
    const unsigned y=read();
    const auto fee=TsTemporal::Price::at(q,y)-TsTemporal::Price::at(j,y);
    std::fprintf(stderr,"R134 %d %u %u %u %u %u %d %d %u %u %u %u %lld\n",
        g.poc,id,r.x,r.y,r.X-r.x,r.Y-r.y,l,t,k,j,y,q,(long long)fee);
    return y;
  }
};
inline thread_local Borders active;
}
''')
    hook='[&](){return m_binDecoder.decodeBin(Ctx::SkipFlag(ctxId));}'
    if src.count(hook)!=2:raise ValueError('different skip path')
    return src.replace(hook,'[&](){return TsR134::active.observe(getCtx(),Ctx::SkipFlag(ctxId),cu.Y(),'+hook+');}')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK)
    a=p.parse_args()
    dest=a.work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    if git('rev-parse','HEAD:source')!=git('rev-parse','65e17ae:source') or git('status','--porcelain','--','source'):
        raise ValueError('signed R131 sources required')
    compile_mirror(dest,suffix_offer=patch,build=a.base.resolve())
    sync_files(f for f in dest.iterdir() if f.is_file())
    files=[dest/'identity.json',Path(__file__),ROOT/'source/Lib/CommonLib/TsBracketOdds.h',
            ROOT/'source/Lib/CommonLib/TsTemporal.h',ROOT/'source/Lib/DecoderLib/CABACReader.cpp',
            ROOT/'scripts/ts_r85_mirror.py']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in files},indent=2)+'\n')
