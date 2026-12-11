// Read-only R31. Input video is an encoder observable, or an explicitly supplied diagnostic source.
#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/TrQuant.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/Picture.h"
#include <array>
#include <cinttypes>
#include <vector>

namespace TsR31
{
using Plane=std::vector<int8_t>;
struct Map
{
  int poc=-1;
  std::array<Plane,3> tags;
  std::array<unsigned,3> width{},height{};
  void initialize(const Picture &picture)
  {
    poc=picture.m_poc;const auto buf=picture.getRecoBuf();
    for(unsigned i=0;i<getNumberValidComponents(buf.chromaFormat);++i)
    {
      const auto &p=buf.get(CompID(i));width[i]=p.width;height[i]=p.height;tags[i].assign(p.width*p.height,0);
    }
  }
  void put(unsigned c,int x,int y,int w,int h,int tag)
  {
    const int xe=std::min(x+w,int(width[c])),ye=std::min(y+h,int(height[c]));
    for(int row=y;row<ye;++row)for(int col=x;col<xe;++col)
    {
      auto &v=tags[c][row*width[c]+col];
      CHECK(v!=0,"Overlapping amplitude classes in the same component");
      v=int8_t(tag);
    }
  }
  void collect(const TransformUnit &tu,TrQuant &tr)
  {
    for(int i=0;i<3;++i)
    {
      const CompID c=CompID(i);
      if(i>=int(tu.blocks.size()) || !tu.blocks[c].valid() || tu.cu->getBdpcmMode(c)!=BdpcmMode::NONE ||
          (isChroma(c) && tu.jointCbCr) || !TU::getCbf(tu,c))continue;
      const auto &a=tu.blocks[c];const auto q=tu.getCoeffs(c);
      if(tu.mtsIdx[c]==MtsType::SKIP)
      {
        for(int y=0;y<int(a.height);++y)for(int x=0;x<int(a.width);++x)
        {
          const int v=int(q.at(x,y));if(!v)continue;
          const int cls=(3+i)*2+(std::abs(v)>1);
          put(i,a.x+x,a.y+y,1,1,v<0?-(cls+1):cls+1);
        }
      }
      else if(!TU::getNstIdx(tu,c) && q.at(0,0)!=0)
      {
        TransType hor,ver;tr.getTrTypes(tu,c,hor,ver);
        if(hor!=TransType::DCT2 || ver!=TransType::DCT2)continue;
        const int v=int(q.at(0,0)),cls=i*2+(std::abs(v)>1);
        put(i,a.x,a.y,a.width,a.height,v<0?-(cls+1):cls+1);
      }
    }
  }
};
inline thread_local Map early;
inline void captureCU(CodingUnit &cu,TrQuant &tr)
{
  const auto *pic=cu.cs->picture;
  if(early.poc!=pic->m_poc)early.initialize(*pic);
  for(const auto &tu:CU::traverseTUs(cu))early.collect(tu,tr);
}
struct Class
{
  uint64_t n=0,negative=0,sse=0,clippedMinus=0,clippedPlus=0;
  int64_t signedError=0,minus=0,plus=0;
};
inline uint64_t hash(uint64_t h,unsigned x){return (h^x)*UINT64_C(1099511628211);}
template<class Original> void inspect(Picture &pic,TrQuant &tr,Original orig,bool decoder,const double *lambda)
{
  Map late;late.initialize(pic);
  for(const auto *tu:pic.m_cs->tus)late.collect(*tu,tr);
  CHECK(decoder && early.poc!=pic.m_poc,"Missing actual inverse-reconstruction classes");
  const auto &map=decoder?early:late;
  const auto rec=pic.getRecoBuf();std::array<Class,12> classes{};
  static thread_local std::array<unsigned,36> witnesses{};
  for(unsigned c=0;c<getNumberValidComponents(rec.chromaFormat);++c)
  {
    const auto &plane=rec.get(CompID(c));const auto &range=pic.m_cs->slice->clpRng(CompID(c));
    const int lo=c==0?pic.m_cs->slice->m_lumaPelMin:range.min,hi=c==0?pic.m_cs->slice->m_lumaPelMax:range.max;
    uint64_t sse=0,tagHash=UINT64_C(14695981039346656037),imgHash=tagHash,srcHash=tagHash,disagree=0;
    for(int y=0;y<int(plane.height);++y)for(int x=0;x<int(plane.width);++x)
    {
      const size_t pos=y*plane.width+x;
      const int tag=map.tags[c][pos],v=plane.at(x,y),o=orig(c,x,y);
      CHECK(v<lo || v>hi,"R31 needs the final clipped reconstruction");
      disagree+=tag!=late.tags[c][pos];
      tagHash=hash(tagHash,unsigned(tag+12));imgHash=hash(imgHash,unsigned(v));srcHash=hash(srcHash,unsigned(o));
      const int64_t e=o-v;sse+=uint64_t(e*e);
      if(!tag)continue;
      const int cls=std::abs(tag)-1,sign=tag>0?1:-1;
      const int minus=std::clamp(v-sign,lo,hi),plus=std::clamp(v+sign,lo,hi);
      const int64_t dm=int64_t(minus-o)*(minus-o)-e*e,dp=int64_t(plus-o)*(plus-o)-e*e;
      auto &r=classes[cls];++r.n;r.negative+=tag<0;r.sse+=e*e;r.signedError+=sign*e;
      r.minus+=dm;r.plus+=dp;r.clippedMinus+=minus==v;r.clippedPlus+=plus==v;
      const int k=cls*3+(minus==v?1:plus==v?2:0);
      if(witnesses[k]<4)
      {
        ++witnesses[k];
        std::fprintf(stderr,"R31_V %d %d %d %d %d %d %d %" PRId64 " %" PRId64 "\n",o,v,sign,lo,hi,minus,plus,dm,dp);
      }
    }
    std::fprintf(stderr,"R31_F %d %u %u %u %d %d %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
         pic.m_poc,c,plane.width,plane.height,lo,hi,sse,tagHash,imgHash,srcHash,disagree);
  }
  for(size_t i=0;i<classes.size();++i)
  {
    const auto &v=classes[i];
    std::fprintf(stderr,"R31_C %d %zu %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRId64 " %" PRId64
        " %" PRId64 " %" PRIu64 " %" PRIu64 "\n",pic.m_poc,i,v.n,v.negative,v.sse,v.signedError,v.minus,v.plus,v.clippedMinus,v.clippedPlus);
  }
  if(lambda)std::fprintf(stderr,"R31_L %d %a %a %a\n",pic.m_poc,lambda[0],lambda[1],lambda[2]);
}
}
