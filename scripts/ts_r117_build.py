#!/usr/bin/env python3
"""Measure edge curvature, raw, grouped and centered adjustments using one fixed R114 reader."""
import argparse
import json
from pathlib import Path
from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r85_point import load,RESULTS
from ts_r115_remainder import TRAIN

WORK=ROOT/'runs/ts_r117'
CURVE=RESULTS/'r115_remainder/c7/identity.json'
MODEL=RESULTS/'r116_near/c7/identity.json'
CAL=RESULTS/'r117_centered/c7/identity.json'


def patch(raw,trace):
    prior=load(CURVE)
    m=load(MODEL);other=load(CAL)
    if (tuple(m['training'])!=TRAIN or tuple(prior['training'])!=TRAIN or
        m['model']!=other['model'] or not other['centered'] or m['sources']!=other['sources']):
        raise ValueError('training controls')
    model=m['model'];a,b=model['common']
    params=[(a,b),*model['pools'],*[(u*b,v*a) for u,v in model['pools']]]
    if max(max(p) for p in params)>=2**43:raise ValueError('mass exceeds proved bound')
    tag='#include "CommonLib/TsTemporal.h"'
    extra=trace+r"""
namespace TsR117
{
static constexpr TsBracketOdds::Mass table[7]={
  @ODDS@
};

int side(int h,int sum,int mask)
{
  if (mask<0) return 0;
  const int z=256*(2*sum-h*((mask&1)+(mask>>1)))+h/2;
  return z>=0 ? z/h : -((-z+h-1)/h);
}

template<class Read>
unsigned audit(const Ctx &ctx,unsigned id,const CompArea &area,Read read)
{
  static const unsigned arm=[](){
    const char *v=std::getenv("HHI_R117_ARM");
    CHECK(!v || v[0]<'0' || v[0]>'3' || v[1],"need R117 diagnostic arm");
    return unsigned(v[0]-'0');
  }();
  auto &a=TsTemporal::active;
  CHECK(!a.current || a.cs->sps->m_tsRaVersion!=114,"need R114");
  const auto &current=*a.current;
  const auto r=a.sites(area);
  CHECK(!r.size(),"empty CU");
  const int k=int(id-Ctx::SkipFlag.Offset);
  const auto zero=[&](unsigned x,unsigned y){ return int(!current.level.at(y*current.stride+x)); };
  int l=-1,t=-1,ls=0,ts=0;
  if (r.x)
  {
    l=zero(r.x-1,r.y)+2*zero(r.x-1,r.Y-1);
    for (unsigned y=r.y;y<r.Y;++y) ls+=zero(r.x-1,y);
  }
  if (r.y)
  {
    t=zero(r.x,r.y-1)+2*zero(r.X-1,r.y-1);
    for (unsigned x=r.x;x<r.X;++x) ts+=zero(x,r.y-1);
  }
  const int n=(l<0?0:l&1)+(t<0?0:t&1);
  const int g=n<k?0:3-(n-k);
  const int s=side(int(r.Y-r.y),ls,l)+side(int(r.X-r.x),ts,t);
  CHECK(s< -1024 || s>1024 || g<0 || g>3,"signal");
  const auto &raw=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
  const unsigned j=TsTemporal::arithmeticRow(id,raw.state_est());
  const int p=int(2*j+1);
  const int64_t z=int64_t(@SLOPE@)*s*(p*(1024-p));
  const int d=int(((z<0?-z:z)+INT64_C(4294967296))>>33);
  unsigned q=j;
  if (!arm) q=unsigned(std::clamp(int(j)+(z<0?-d:d),0,511));
  else if (g) q=TsBracketOdds::project(j,table[arm==1 ? 0 : arm==2 ? g : 3+g]);
  TsWire::trace.offer(28,id,64*j+32,64*q+32);
  const unsigned b=read();
  std::fprintf(stderr,"R117 %d %d %d %d %d %d %u %u %u\n",l,t,k,ls,ts,s,j,b,q);
  return b;
}
}
"""
    extra=extra.replace('@ODDS@',',\n  '.join(f'{{UINT64_C({x}),UINT64_C({y})}}' for x,y in params))
    extra=extra.replace('@SLOPE@',str(prior['k']))
    src=insert_once(raw,tag,tag+'\n'+extra)
    hook='return m_binDecoder.decodeBin(Ctx::SkipFlag(ctxId));'
    if src.count(hook)!=2:raise ValueError('skip hook')
    return src.replace(hook,'return TsR117::audit(getCtx(),Ctx::SkipFlag(ctxId),cu.Y(),[&](){'+hook+'});')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    dest=p.parse_args().work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=patch,build=ROOT/'build/r114')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',CURVE,MODEL,CAL,Path(__file__),ROOT/'lean/TSPred/CenteredNear.lean']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
