// Exact analysis of the spatial DC tree on a frozen final picture.
#pragma once
#include "ts_r33_probe.h"
namespace TsR36
{
using namespace TsSparseDC;
struct Branch
{
  int64_t dist=0;
  unsigned bits=1,adjusted=0,splits=0,positive=0,negative=0,pixels=0;
};
inline int64_t cost(const Branch &p,int64_t lambda){return scale*p.dist+lambda*p.bits;}
inline Branch constant(const Action &a,const TsSparseDC::Area &z,bool split)
{
  return {a.distortion,unsigned(1+int(split)+ampBits(std::abs(a.d))),1,0,unsigned(a.d>0),unsigned(a.d<0),unsigned(z.w*z.h)};
}
struct Node
{
  std::array<Branch,2> best{},root{};
  uint64_t oracle=0,sites=1;
};
template<class Original> Node search(const CPelBuf &plane,Original &original,const TsSparseDC::Area &z,int stepX,int stepY,
                                     int lo,int hi,int64_t lambda)
{
  const int nx=(z.w+stepX-1)/stepX,ny=(z.h+stepY-1)/stepY;
  const bool split=nx>1 || ny>1;
  const auto a=choice(plane,original,z,lo,hi,lambda);
  Node node;
  for(int k=0;k<2;++k)
  {
    const auto leaf=constant(k?a.full:a.unit,z,split);
    if(cost(leaf,lambda)<cost(node.best[k],lambda))node.best[k]=leaf;
    node.root[k]=node.best[k];
  }
  if(!split){node.oracle=std::max<int64_t>(0,a.full.score);return node;}
  TsSparseDC::Area left=z,right=z;
  if(nx>=ny && nx>1){left.w=(nx/2)*stepX;right.x+=left.w;right.w-=left.w;}
  else{left.h=(ny/2)*stepY;right.y+=left.h;right.h-=left.h;}
  const auto l=search(plane,original,left,stepX,stepY,lo,hi,lambda);
  const auto r=search(plane,original,right,stepX,stepY,lo,hi,lambda);
  node.oracle=l.oracle+r.oracle;node.sites+=l.sites+r.sites;
  for(int k=0;k<2;++k)
  {
    const auto &u=l.best[k],&v=r.best[k];
    Branch children{u.dist+v.dist,2+u.bits+v.bits,u.adjusted+v.adjusted,1+u.splits+v.splits,
                    u.positive+v.positive,u.negative+v.negative,u.pixels+v.pixels};
    if(cost(children,lambda)<cost(node.best[k],lambda))node.best[k]=children;
  }
  return node;
}
template<class Original> void inspect(Picture &pic,Original original)
{
  const auto &lam=TsR33::lambdas().at(pic.m_poc);const auto rec=pic.getRecoBuf();
  for(unsigned c=0;c<getNumberValidComponents(rec.chromaFormat);++c)
  {
    const CompID id=CompID(c);const auto plane=rec.get(id);const auto &range=pic.m_cs->slice->clpRng(id);
    const int lo=c?range.min:pic.m_cs->slice->m_lumaPelMin,hi=c?range.max:pic.m_cs->slice->m_lumaPelMax;
    const int64_t l=std::llround(lam[c]*scale);
    const TsSparseDC::Area whole{0,0,int(plane.width),int(plane.height),false};
    const int sx=4>>getComponentScaleX(id,rec.chromaFormat),sy=4>>getComponentScaleY(id,rec.chromaFormat);
    auto o=[&](int x,int y){return original(c,x,y);};
    const auto node=search(plane,o,whole,sx,sy,lo,hi,l);
    for(int root=0;root<2;++root)for(int full=0;full<2;++full)
    {
      const auto &z=(root?node.root:node.best)[full];
      CHECK(z.positive+z.negative!=z.adjusted || z.dist>0 ||
            cost(z,l)>l,"R36 tree failed its all-zero competitor");
      std::fprintf(stderr,"R36_C %d %u %d %d %" PRIu64 " %u %u %u %u %u %u %" PRId64 " %" PRId64 "\n",
        pic.m_poc,c,root,full,node.sites,z.bits,z.splits,z.adjusted,z.positive,z.negative,z.pixels,z.dist,l);
    }
  }
}
}
