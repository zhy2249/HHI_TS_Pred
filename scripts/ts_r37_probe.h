#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Picture.h"
#include <array>
#include <cinttypes>

namespace TsR37
{
inline int nearest(int v){return v>=1020?255:(v&3)==2?-1:(v+2)/4;}
inline int axis(int l,int r)
{
  const int a=nearest(l),b=nearest(r);
  return a<0 || b<0 || ((a+b)&1)?-1:2*(a+b);
}
inline int rounded(int z){return z<0?-((-z+2)/4):(z+2)/4;}
struct Cell {uint64_t n=0,changed=0;int64_t corr=0,energy=0;std::array<int64_t,5> delta{};};
inline void observe(Cell &z,int v,int target,int o,int lo,int hi)
{
  ++z.n;const int t=target-v,e=o-v;z.changed+=t!=0;z.corr+=int64_t(e)*t;z.energy+=int64_t(t)*t;
  for(int k=1;k<=4;++k){const int d=std::clamp(v+rounded(k*t),lo,hi)-v;z.delta[k]+=int64_t(d)*d-2*int64_t(e)*d;}
}
template<class Original> void inspect(Picture &pic,Original original)
{
  const auto rec=pic.getRecoBuf();static thread_local std::array<unsigned,24> witnesses{};
  for(unsigned ci=0;ci<getNumberValidComponents(rec.chromaFormat);++ci)
  {
    auto c=CompID(ci);CHECK(pic.m_cs->sps->m_bitDepths[toChannelType(c)]!=10,"R37 screen requires ten-bit internal");
    const auto p=rec.get(c);const int w=p.width,h=p.height;
    const int lo=ci?pic.m_cs->slice->clpRng(c).min:pic.m_cs->slice->m_lumaPelMin;
    const int hi=std::min(1020,ci?pic.m_cs->slice->clpRng(c).max:pic.m_cs->slice->m_lumaPelMax);
    CHECK(lo>hi,"No admissible source range");
    std::array<Cell,5> rows{};uint64_t base=0,snaps=0;int64_t rangeDelta=0;
    for(int y=0;y<h;++y)for(int x=0;x<w;++x)
    {
      const int old=p.at(x,y),o=original(ci,x,y),v=std::clamp(old,lo,hi);
      CHECK(o<0 || o>1020 || o%4 || old<lo,"Wrong original lattice or reconstruction range");
      const int64_t er=old-o,e=v-o;const int64_t delta=e*e-er*er;CHECK(delta>0,"Source-maximum projection raised SSE");
      base+=er*er;rangeDelta+=delta;snaps+=v!=old;
      const int closest=nearest(v);
      if(closest>=0)observe(rows[4],v,4*closest,o,lo,hi);
      if(!x || !y || x+1==w || y+1==h)continue;
      const int l=p.at(x-1,y),r=p.at(x+1,y),u=p.at(x,y-1),d=p.at(x,y+1);
      const int a=axis(l,r),b=axis(u,d);
      if((a<0 && b<0) || (a>=0 && b>=0 && a!=b))continue;
      const int target=std::max(a,b),support=1+int(a>=0 && b>=0),cls=(support-1)*2+int(std::abs(target-v)<=2);
      observe(rows[cls],v,target,o,lo,hi);
      const unsigned bin=8*ci+2*cls+int(target!=v);
      if(witnesses[bin]<8)
      {
        const int k=int(witnesses[bin]++%5),yy=std::clamp(v+rounded(k*(target-v)),lo,hi);
        std::fprintf(stderr,"R37_V %d %d %d %d %d %d %d %d %d %d %d %d %d %d %" PRId64 "\n",
          l,r,u,d,v,o,lo,hi,a,b,target,support,k,yy,int64_t(yy-o)*(yy-o)-e*e);
      }
    }
    std::fprintf(stderr,"R37_F %d %u %" PRIu64 " %" PRId64 " %" PRIu64 "\n",pic.m_poc,ci,base,rangeDelta,snaps);
    for(size_t k=0;k<rows.size();++k)
    {
      const auto &z=rows[k];std::fprintf(stderr,"R37_C %d %u %zu %" PRIu64 " %" PRIu64 " %" PRId64 " %" PRId64,
          pic.m_poc,ci,k,z.n,z.changed,z.corr,z.energy);
      for(auto v:z.delta){std::fprintf(stderr," %" PRId64,v);}
      std::fputc('\n',stderr);
    }
  }
}
}
