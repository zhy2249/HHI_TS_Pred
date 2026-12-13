#!/usr/bin/env python3
"""Apply the frozen selection and slope inside the R102 skip call, with a separate arithmetic state."""
import argparse
import json
from pathlib import Path
from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r103_model import WORK,freeze


def patch(raw,trace,model):
    tag='#include "CommonLib/TsTemporal.h"'
    src=insert_once(raw,tag,tag+'\n'+trace+'\n'+r"""
namespace TsR103
{
constexpr auto makeCentres()
{
  std::array<std::array<uint16_t,1025>,7> x{};
@CENTRES@
  return x;
}
inline constexpr auto centres=makeCentres();
template<class Read>
unsigned observe(const Ctx &ctx,unsigned id,const CompArea &area,Read read)
{
  const auto &a=TsTemporal::active;
  if (!a.current || !a.bracket.right) return read();
  const auto region=a.sites(area);
  const unsigned n=region.size();
  if (!n) return read();
  CHECK(n>1024 || !a.bracket.left,"R103 region");
  const unsigned l=TsTwoReference::area(*a.bracket.left,region);
  const unsigned r=TsTwoReference::area(*a.bracket.right,region);
  const bool adj=a.bracket.left->poc+1==a.current->poc;
  CHECK(adj!=(a.prior!=nullptr) || l>n || r>n,"R103 temporal input");
  const unsigned g=adj ? (r ? (l ? 3 : 1) : 0) : (l+r ? (l && r ? 6 : 5) : 0);
  const unsigned d=g==6 ? 2*n : n;
  const unsigned z=(1024*(adj ? r : l+r)+d/2)/d;
  const unsigned c=centres[g][n] ? centres[g][n]-1 : z;
  const int s=int(z)-int(c);
  const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
  const unsigned j=TsTemporal::arithmeticRow(id,m.state_est());
  const unsigned p=2*j+1;
  const int64_t x=int64_t(@SLOPE@)*s*(p*(1024-p));
  const int delta=int(((x<0?-x:x)+INT64_C(4294967296))>>33);
  const unsigned q=unsigned(std::clamp(int(j)+(x<0?-delta:delta),0,511));
  TsWire::trace.offer(28,id,64*j+32,64*q+32);
  const unsigned b=read();
  const int64_t charge=TsTemporal::Price::at(q,b)-TsTemporal::Price::at(j,b);
  std::fprintf(stderr,"R103 %u %u %u %u %u %u %u %u %u %u %lld\n",
         unsigned(adj),l,r,n,j,b,g,z,c,q,(long long)charge);
  return b;
}
}
""".replace('@SLOPE@',str(model['k'])).replace('@CENTRES@','\n'.join(
        f'  x[{g}][{n}]={z+1};' for g,n,z in model['centres'])))
    tag='return m_binDecoder.decodeBin(Ctx::SkipFlag(ctxId));'
    if src.count(tag)!=2:raise ValueError('skip hook')
    return src.replace(tag,'return TsR103::observe(getCtx(),Ctx::SkipFlag(ctxId),cu.Y(),[&](){'+tag+'});')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    work=p.parse_args().work.resolve()
    m=freeze(work)
    dest=work/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=lambda raw,trace:patch(raw,trace,m),build=ROOT/'build/r102')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',work/'model.json',Path(__file__),ROOT/'lean/TSPred/SupportDensity.lean']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
