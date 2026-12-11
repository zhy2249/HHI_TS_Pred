#pragma once
#include "ts_r34_probe.h"

namespace TsR35
{
struct Acc {uint64_t n=0;int64_t cross=0,energy=0;std::array<int64_t,33> loss{};std::array<int64_t,3> direct{};};
struct Storage
{
  std::vector<TsR34::Bin> flat;
  std::map<std::array<int,3>,TsR34::Bin> clipped;
  std::array<Acc,16> bands{};
};
inline int roundDiv(int z,int d){return z<0?-((-z+d/2)/d):(z+d/2)/d;}
inline int median(int h,int v){return h>0 && v>0?std::min(h,v):h<0 && v<0?std::max(h,v):0;}
inline void price(Storage&s,const TsR34::Bin&b,int t,int down,int up,int den)
{
  if(!b.n)return;
  auto &r=s.bands[floorLog2(unsigned(std::abs(t)))];
  for(int k=-16;k<=16;++k){const int d=std::clamp(roundDiv(k*t,den),-down,up);r.loss[k+16]+=b.n*d*d-2*b.err*d;}
}
inline void add(Storage&s,int t,int err,int down,int up,int den,int maxMagnitude)
{
  if(!t)return;
  const int radius=(16*std::abs(t)+den/2)/den;
  auto &b=std::abs(t)<=maxMagnitude && down>=radius && up>=radius ? s.flat[t+maxMagnitude]:
          s.clipped[{t,std::min(down,radius),std::min(up,radius)}];
  ++b.n;b.err+=err;
  auto &r=s.bands[floorLog2(unsigned(std::abs(t)))];++r.n;r.cross+=int64_t(t)*err;r.energy+=int64_t(t)*t;
  const int check[]={-16,-3,11};
  for(int i=0;i<3;++i){const int d=std::clamp(roundDiv(check[i]*t,den),-down,up);r.direct[i]+=d*d-2*int64_t(err)*d;}
}
template<class Original> void inspect(Picture&pic,Original original)
{
  CHECK(TsR34::first.poc!=pic.m_poc,"Missing same-picture before-DBF input");const auto rec=pic.getRecoBuf();
  static thread_local std::array<unsigned,18> witness{};
  for(unsigned ci=0;ci<getNumberValidComponents(rec.chromaFormat);++ci)
  {
    const auto c=CompID(ci);const auto plane=rec.get(c);const int w=plane.width,h=plane.height;
    const int bitDepth=pic.m_cs->sps->m_bitDepths[toChannelType(c)],span=(1<<bitDepth)-1;
    const int lo=ci?pic.m_cs->slice->clpRng(c).min:pic.m_cs->slice->m_lumaPelMin;
    const int hi=ci?pic.m_cs->slice->clpRng(c).max:pic.m_cs->slice->m_lumaPelMax;
    std::vector<int8_t> cbf(w*h,-1);
    for(const auto *tu:pic.m_cs->tus)
    {
      if(ci>=tu->blocks.size() || !tu->blocks[c].valid())continue;
      const auto &a=tu->blocks[c];const bool coded=TU::getCbf(*tu,c) || (ci && tu->jointCbCr);
      for(int y=a.y;y<std::min(h,int(a.y+a.height));++y)for(int x=a.x;x<std::min(w,int(a.x+a.width));++x)
      {auto &v=cbf[y*w+x];CHECK(v>=0,"R35 overlapping transform coverage");v=int8_t(coded);}
    }
    Storage st[2][2];
    for(int f=0;f<2;++f)for(auto &a:st[f])a.flat.resize(2*(f+1)*span+1);
    uint64_t total=0,covered=0;
    for(int y=0;y<h;++y)for(int x=0;x<w;++x)
    {
      const int i=y*w+x,o=original(ci,x,y),v=plane.at(x,y),err=o-v;
      total+=int64_t(err)*err;CHECK(v<lo || v>hi,"Expected final clipping");
      if(cbf[i]>=0){++covered;add(st[0][cbf[i]],v-TsR34::first.pre[ci][i],err,v-lo,hi-v,16,span);}
      if(x==0 || y==0 || x+1==w || y+1==h)continue;
      const int l=plane.at(x-1,y),r=plane.at(x+1,y),u=plane.at(x,y-1),d=plane.at(x,y+1);
      const int h2=l+r-2*v,v2=u+d-2*v,t=median(h2,v2);
      if(!t)continue;
      const bool extreme=(v<std::min({l,r,u,d})) || (v>std::max({l,r,u,d}));
      add(st[1][int(extreme)],t,err,v-lo,hi-v,32,2*span);
      const unsigned key=6*ci+3*int(extreme)+(t>0?1:0)+int(std::abs(t)>32);
      if(witness[key]<8)
      {
        const int ks[]={-16,-9,-1,1,5,8,13,16};const int k=ks[witness[key]++];
        const int out=std::clamp(v+roundDiv(k*t,32),lo,hi);
        std::fprintf(stderr,"R35_V %d %d %d %d %d %d %d %d %d %d %d %d %" PRId64 "\n",
             l,v,r,u,d,int(extreme),t,k,lo,hi,o,out,int64_t(out-o)*(out-o)-int64_t(err)*err);
      }
    }
    std::fprintf(stderr,"R35_F %d %u %d %" PRIu64 " %" PRIu64 "\n",pic.m_poc,ci,bitDepth,covered,total);
    for(int f=0;f<2;++f)for(int g=0;g<2;++g)
    {
      auto &a=st[f][g];const int maxMag=(f+1)*span,den=f?32:16;
      for(int t=-maxMag;t<=maxMag;++t)if(t)price(a,a.flat[t+maxMag],t,std::abs(t),std::abs(t),den);
      for(auto &v:a.clipped)price(a,v.second,v.first[0],v.first[1],v.first[2],den);
      for(int band=0;band<=bitDepth;++band)
      {
        const auto &row=a.bands[band];if(!row.n)continue;
        CHECK(row.direct[0]!=row.loss[0] || row.direct[1]!=row.loss[13] || row.direct[2]!=row.loss[27] || row.loss[16],"R35 exact SSE mismatch");
        std::fprintf(stderr,"R35_C %d %u %d %d %d %" PRIu64 " %" PRId64 " %" PRId64,
          pic.m_poc,ci,f,g,band,row.n,row.energy,row.cross);
        for(auto v:row.loss)std::fprintf(stderr," %" PRId64,v);
        std::fputc('\n',stderr);
      }
    }
  }
}
}
