#!/usr/bin/env python3
"""Instrument the native R136 skip rows with a two-entry transition lookup and picture-local expert feedback."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,git,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r136_observe import REV

WORK=ROOT/'runs/ts_r142'


def patch(src,trace):
    tag='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,tag,tag+'\n'+trace+r'''
namespace TsR142
{
struct Observer
{
  unsigned mode=0;
  unsigned rows[2][2][512]{};
  int poc=-1;
  int64_t score[2]{};
  Observer()
  {
    const char *path=std::getenv("HHI_R118_TABLE");
    CHECK(!path || !*path,"missing transition table");
    std::ifstream file(path);
    CHECK(!(file>>mode) || mode>6,"bad intervention");
    for(auto &block:rows)for(auto &line:block)for(auto &j:line)
      CHECK(!(file>>j) || j>=512,"bad transition row");
    std::string tail;
    CHECK(file>>tail,"trailing values");
  }
  template<class F> unsigned observe(Ctx &ctx,unsigned id,const CompArea &a,F read)
  {
    const auto &s=TsTemporal::active;
    CHECK(!s.current || !s.current->online || s.cs->sps->m_tsRaVersion!=136,"not R136");
    const auto &g=*s.current;
    const auto r=s.sites(a);
    if(g.poc!=poc){poc=g.poc;score[0]=score[1]=0;}
    const unsigned k=id-Ctx::SkipFlag.Offset;
    CHECK(!r.size() || k>2,"invalid native context");
    const unsigned index=TsBorderOdds::index(g,r,k);
    const int l=int(index%25/5)-1,t=int(index%5)-1;
    const bool valid=l>=0 && t>=0 && int(k)<=l%2+t%2;
    const unsigned f=valid ? unsigned(l/2+t/2) : k;
    const unsigned m=k>f?k-f:0;
    const auto &model=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    const unsigned j=TsTemporal::arithmeticRow(id,model.state_est());
    const unsigned full=m?rows[0][m-1][j]:j;
    const unsigned hedge=m?rows[1][m-1][j]:j;
    const unsigned other=mode>=5?hedge:j;
    auto &state=score[(mode==4 || mode==6) && k==2];
    const auto before=state;
    const unsigned q=mode==0?j:mode==1?full:mode==2?hedge:TsTemporalOnline::combine(other,full,before);
    TsWire::trace.offer(28,id,64*j+32,64*q+32);
    const unsigned b=read();
    const auto delta=TsTemporal::Price::at(q,b)-TsTemporal::Price::at(j,b);
    if(mode>=3 && m)
      state=TsTemporalEvidence::advance(state,TsTemporal::Price::at(other,b)-TsTemporal::Price::at(full,b));
    std::fprintf(stderr,"R142 %d %u %u %u %u %u %d %d %u %u %u %u %u %lld %lld %u %u %lld\n",
        poc,id,r.x,r.y,r.X-r.x,r.Y-r.y,l,t,k,j,m,full,hedge,(long long)before,(long long)state,
        b,q,(long long)delta);
    return b;
  }
};
inline thread_local Observer current;
}
''')
    hook='[&](){return m_binDecoder.decodeBin(Ctx::SkipFlag(ctxId));}'
    if src.count(hook)!=2:raise ValueError('skip site changed')
    return src.replace(hook,'[&](){return TsR142::current.observe(getCtx(),Ctx::SkipFlag(ctxId),cu.Y(),'+hook+');}')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK)
    a=p.parse_args()
    dest=a.work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    if git('rev-parse','HEAD:source')!=git('rev-parse',REV+':source') or git('status','--porcelain','--','source'):
        raise ValueError('expected R136 sources')
    compile_mirror(dest,suffix_offer=patch,build=a.base.resolve())
    sync_files(f for f in dest.iterdir() if f.is_file())
    files=[dest/'identity.json',Path(__file__),ROOT/'source/Lib/CommonLib/TsBorderOdds.h',
           ROOT/'source/Lib/CommonLib/TsTemporalEvidence.h',ROOT/'source/Lib/CommonLib/TsTemporal.h',
           ROOT/'source/Lib/DecoderLib/CABACReader.cpp',ROOT/'scripts/ts_r85_mirror.py']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in files},indent=2)+'\n')
