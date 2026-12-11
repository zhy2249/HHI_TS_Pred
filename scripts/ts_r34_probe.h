#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Picture.h"
#include "CommonLib/UnitTools.h"
#include <array>
#include <cinttypes>
#include <map>
#include <vector>

namespace TsR34
{
inline int rounded(int z){return z<0?-((-z+8)/16):(z+8)/16;}
struct Bin { int64_t n=0,err=0; };
struct First
{
  int poc=-1;std::array<std::vector<Pel>,3> pre;
  void take(Picture &p)
  {
    poc=p.m_poc;const auto r=p.getRecoBuf();
    for(unsigned c=0;c<getNumberValidComponents(r.chromaFormat);++c)
    {
      const auto &plane=r.get(CompID(c));auto &dst=pre[c];dst.resize(plane.width*plane.height);
      for(unsigned y=0;y<plane.height;++y)
        std::copy_n(plane.bufAt(0,y),plane.width,dst.begin()+y*plane.width);
    }
  }
};
inline thread_local First first;
struct Cell
{
  uint64_t samples=0,nonzero=0,sse=0;
  int64_t energy=0,correlation=0;
  std::array<int64_t,33> differences{};
  std::array<int64_t,3> reference{};
  std::vector<Bin> flat;
  std::map<std::array<int,3>,Bin> clipped;
};
inline void deposit(Cell &z,int t,int down,int up,int error,int span)
{
  ++z.samples;z.sse+=int64_t(error)*error;
  if(!t)return;
  ++z.nonzero;z.energy+=int64_t(t)*t;z.correlation+=int64_t(t)*error;
  const int radius=std::abs(t);
  auto &b=(radius<=span && down>=radius && up>=radius)?z.flat[t+span]:
          z.clipped[{t,std::min(down,radius),std::min(up,radius)}];
  ++b.n;b.err+=error;
  const int checks[]={-16,-3,11};
  for(int i=0;i<3;++i){const int d=std::clamp(rounded(checks[i]*t),-down,up);z.reference[i]+=d*d-2*int64_t(error)*d;}
}
inline void add(Cell &z,int t,int down,int up,const Bin &b)
{
  if(!b.n)return;
  for(int k=-16;k<=16;++k)
  {
    const int d=std::clamp(rounded(k*t),-down,up);
    z.differences[k+16]+=b.n*d*d-2*b.err*d;
  }
}
template<class Original> void inspect(Picture &pic,Original original)
{
  CHECK(first.poc!=pic.m_poc,"Native filter input is not from this picture");
  const auto rec=pic.getRecoBuf();static thread_local std::array<unsigned,36> samples{};
  for(unsigned ci=0;ci<getNumberValidComponents(rec.chromaFormat);++ci)
  {
    const CompID c=CompID(ci);const auto plane=rec.get(c);const int w=plane.width,h=plane.height;
    const int lo=ci?pic.m_cs->slice->clpRng(c).min:pic.m_cs->slice->m_lumaPelMin;
    const int hi=ci?pic.m_cs->slice->clpRng(c).max:pic.m_cs->slice->m_lumaPelMax;
    std::vector<int8_t> tag(w*h,-1);
    for(const auto *tu:pic.m_cs->tus)
    {
      if(ci>=tu->blocks.size() || !tu->blocks[c].valid())continue;
      const auto &a=tu->blocks[c];const bool coded=TU::getCbf(*tu,c) || (ci && tu->jointCbCr);
      const bool ts=coded && tu->mtsIdx[c]==MtsType::SKIP && tu->cu->getBdpcmMode(c)==BdpcmMode::NONE && !(ci && tu->jointCbCr);
      const int kind=!coded?0:ts?2:1;
      for(int y=a.y;y<std::min(int(a.y+a.height),h);++y)for(int x=a.x;x<std::min(int(a.x+a.width),w);++x)
      {auto &val=tag[y*w+x];CHECK(val>=0,"R34 overlapping support");val=int8_t(kind);}
    }
    const int span=(1<<pic.m_cs->sps->m_bitDepths[toChannelType(c)])-1;
    std::array<Cell,3> rows;for(auto &z:rows)z.flat.resize(2*span+1);
    uint64_t total=0,uncovered=0;uint64_t preHash=UINT64_C(14695981039346656037);
    for(int y=0;y<h;++y)for(int x=0;x<w;++x)
    {
      const int pos=y*w+x,b=first.pre[ci][pos],v=plane.at(x,y),o=original(ci,x,y),e=o-v,t=v-b;
      CHECK(v<lo || v>hi,"R34 final input was not clipped");
      total+=int64_t(e)*e;preHash=(preHash^unsigned(b))*UINT64_C(1099511628211);
      if(tag[pos]<0){++uncovered;continue;}
      deposit(rows[tag[pos]],t,v-lo,hi-v,e,span);
      if(!t)continue;
      const unsigned bucket=ci*12+tag[pos]*4+int(t>0)+2*int(v-lo<std::abs(t) || hi-v<std::abs(t));
      if(samples[bucket]<8)
      {
        const int ks[]={-16,-9,-1,1,5,8,13,16};const int k=ks[samples[bucket]++];
        const int yy=std::clamp(v+rounded(k*t),lo,hi);
        std::fprintf(stderr,"R34_V %d %d %d %d %d %d %d %d %" PRId64 "\n",o,b,v,k,lo,hi,rounded(k*t),yy,
            int64_t(yy-o)*(yy-o)-int64_t(e)*e);
      }
    }
    std::fprintf(stderr,"R34_F %d %u %d %d %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",pic.m_poc,ci,w,h,total,uncovered,preHash);
    for(unsigned j=0;j<3;++j)
    {
      auto &z=rows[j];
      for(int t=-span;t<=span;++t)add(z,t,std::abs(t),std::abs(t),z.flat[t+span]);
      for(const auto &v:z.clipped)add(z,v.first[0],v.first[1],v.first[2],v.second);
      CHECK(z.differences[0]!=z.reference[0] || z.differences[13]!=z.reference[1] ||
            z.differences[27]!=z.reference[2] || z.differences[16]!=0,"R34 native bucket SSE mismatch");
      std::fprintf(stderr,"R34_C %d %u %u %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRId64 " %" PRId64,
               pic.m_poc,ci,j,z.samples,z.nonzero,z.sse,z.energy,z.correlation);
      for(auto v:z.differences)std::fprintf(stderr," %" PRId64,v);
      std::fputc('\n',stderr);
    }
  }
}
}
