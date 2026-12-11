// Research-only native picture replay of disjoint constant-amplitude block proposals.
#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Picture.h"
#include "CommonLib/UnitTools.h"
#include <array>
#include <cinttypes>
#include <vector>

namespace TsR32
{
struct Block
{
  int x,y,w,h,cls,dc,step=0;
  int64_t boundary[2]{},sse[2]{};
  uint64_t changed[2]{};
};
struct Edge { int l,r; int val[4]; };
struct Summary
{
  uint64_t blocks=0,active=0,pixels=0,moved=0,base=0,correct=0,wrong=0;
  int64_t delta=0,opposite=0,oracle=0,independent=0;
};
inline int move(int x,int sign,int lo,int hi){return std::clamp(x+sign,lo,hi)-x;}
inline int j(int a,int b,int c,int d){return 3*b-a-3*c+d;}
inline int choose(int64_t m,int64_t p){return m<0 && m<=p?-1:p<0?1:0;}

template<class Original> void inspect(Picture &pic,Original original)
{
  const auto rec=pic.getRecoBuf();
  static thread_local std::array<unsigned,12> edgeWitness{},pixelWitness{};
  for(unsigned ci=0;ci<getNumberValidComponents(rec.chromaFormat);++ci)
  {
    const auto c=CompID(ci);const auto &plane=rec.get(c);const int w=plane.width,h=plane.height;
    const auto &range=pic.m_cs->slice->clpRng(c);
    const int lo=ci==0?pic.m_cs->slice->m_lumaPelMin:range.min,hi=ci==0?pic.m_cs->slice->m_lumaPelMax:range.max;
    std::vector<int> owner(w*h,-1);std::vector<Block> blocks;
    for(const auto *ptr:pic.m_cs->tus)
    {
      const auto &tu=*ptr;
      if(ci>=tu.blocks.size() || !tu.blocks[c].valid())continue;
      const auto &a=tu.blocks[c];if(a.x>=w || a.y>=h)continue;
      const int bw=std::min<int>(a.width,w-a.x),bh=std::min<int>(a.height,h-a.y);
      const bool coded=TU::getCbf(tu,c);
      const bool skip=tu.mtsIdx[c]==MtsType::SKIP && coded;
      const bool eligible=tu.cu->getBdpcmMode(c)==BdpcmMode::NONE && !(ci && tu.jointCbCr) && tu.cu->predMode!=MODE_PLT;
      const int dc=coded?int(tu.getCoeffs(c).at(0,0)):0;
      const int id=int(blocks.size());blocks.push_back({a.x,a.y,bw,bh,eligible?int(skip):-1,dc!=0});
      for(int y=a.y;y<a.y+bh;++y)
        for(int x=a.x;x<a.x+bw;++x){CHECK(owner[y*w+x]>=0,"R32 overlapping leaf areas");owner[y*w+x]=id;}
    }

    std::vector<Edge> edges;uint64_t before=0,after=0;
    const auto edge=[&](int l1,int l0,int r0,int r1)
    {
      const int l=owner[l0],r=owner[r0];
      if(l<0 || r<0 || l==r || owner[l1]!=l || owner[r1]!=r)return;
      const auto at=[&](int i){return int(plane.at(i%w,i/w));};
      Edge e{l,r,{at(l1),at(l0),at(r0),at(r1)}};edges.push_back(e);
      const auto *v=e.val;const int old=j(v[0],v[1],v[2],v[3]),orig=std::abs(old);before+=orig;
      for(int k=0;k<2;++k)
      {
        const int s=2*k-1;
        blocks[l].boundary[k]+=std::abs(old+6*move(v[1],s,lo,hi)-2*move(v[0],s,lo,hi))-orig;
        blocks[r].boundary[k]+=std::abs(old-6*move(v[2],s,lo,hi)+2*move(v[3],s,lo,hi))-orig;
      }
    };
    for(const auto &z:blocks)
    {
      const int right=z.x+z.w,bottom=z.y+z.h;
      if(z.w>=2 && right+1<w)for(int y=z.y;y<bottom;++y){int t=y*w+right;edge(t-2,t-1,t,t+1);}
      if(z.h>=2 && bottom+1<h)for(int x=z.x;x<right;++x){int t=bottom*w+x;edge(t-2*w,t-w,t,t+w);}
    }
    for(auto &z:blocks)z.step=z.cls<0?0:choose(z.boundary[0],z.boundary[1]);
    for(const auto &e:edges)
    {
      const int l=blocks[e.l].step,r=blocks[e.r].step;const auto *v=e.val;
      const int d0=move(v[0],l,lo,hi),d1=move(v[1],l,lo,hi),d2=move(v[2],r,lo,hi),d3=move(v[3],r,lo,hi);
      const int old=j(v[0],v[1],v[2],v[3]),now=j(v[0]+d0,v[1]+d1,v[2]+d2,v[3]+d3);
      CHECK(2*std::abs(now)>std::abs(old+6*d1-2*d0)+std::abs(old-6*d2+2*d3),"Boundary midpoint inequality");
      after+=std::abs(now);
      const unsigned k=ci*3+unsigned((l!=0)+(r!=0));
      if(edgeWitness[k]<8)
      {
        ++edgeWitness[k];
        std::fprintf(stderr,"R32_E %d %d %d %d %d %d %d %d %d %d\n",v[0],v[1],v[2],v[3],lo,hi,l,r,old,now);
      }
    }
    std::array<Summary,4> sums{};uint64_t allSse=0;
    for(int y=0;y<h;++y)for(int x=0;x<w;++x)
    {
      const int orig=original(ci,x,y),v=plane.at(x,y);const int64_t error=v-orig;
      allSse+=error*error;
      const int id=owner[y*w+x];if(id<0 || blocks[id].cls<0)continue;
      auto &z=blocks[id];auto &sum=sums[z.cls*2+z.dc];sum.base+=error*error;
      for(int k=0;k<2;++k)
      {
        const int d=move(v,2*k-1,lo,hi);z.sse[k]+=2*error*d+d*d;z.changed[k]+=d!=0;
      }
      unsigned key=ci*3+unsigned(z.step+1);
      if(pixelWitness[key]<6)
      {
        ++pixelWitness[key];const int m=std::clamp(v-1,lo,hi),p=std::clamp(v+1,lo,hi);
        std::fprintf(stderr,"R32_V %d %d 1 %d %d %d %d %" PRId64 " %" PRId64 "\n",orig,v,lo,hi,m,p,
           int64_t(m-orig)*(m-orig)-error*error,int64_t(p-orig)*(p-orig)-error*error);
      }
    }
    int64_t bound=0;
    for(const auto &z:blocks)
    {
      if(z.cls<0)continue;
      auto &s=sums[z.cls*2+z.dc];++s.blocks;s.pixels+=z.w*z.h;
      s.oracle+=std::min<int64_t>({0,z.sse[0],z.sse[1]});
      if(!z.step)continue;
      const int k=z.step>0; ++s.active;s.moved+=z.changed[k];
      s.delta+=z.sse[k];s.opposite+=z.sse[1-k];s.correct+=z.sse[k]<0;s.wrong+=z.sse[k]>0;
      s.independent+=z.boundary[k];bound+=z.boundary[k];
    }
    CHECK(bound>0 || int64_t(2*after)>int64_t(2*before)+bound,"Whole-picture edge contraction or owner partition failed");
    std::fprintf(stderr,"R32_F %d %u %d %d %zu %" PRIu64 " %" PRIu64 " %" PRId64 " %" PRIu64 "\n",
           pic.m_poc,ci,w,h,edges.size(),before,after,bound,allSse);
    for(unsigned k=0;k<4;++k)
    {
      const auto &s=sums[k];
      std::fprintf(stderr,"R32_C %d %u %u %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
         " %" PRId64 " %" PRId64 " %" PRId64 " %" PRIu64 " %" PRIu64 " %" PRId64 "\n",
         pic.m_poc,ci,k,s.blocks,s.active,s.pixels,s.moved,s.base,s.delta,s.opposite,s.oracle,s.correct,s.wrong,s.independent);
    }
  }
}
}
