// R33 experimental spatial common-mode residual. Input source samples are used only by the encoder.
#pragma once
#include "CodingStructure.h"
#include "UnitTools.h"
#include "Picture.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <vector>

namespace TsSparseDC
{
constexpr int64_t scale=65536;
inline int log2floor(unsigned v){return floorLog2(v);}
inline int ampBits(unsigned a){return 2+2*log2floor(a);}
inline int edgeBits(unsigned distance){return 2+2*log2floor(distance);}
struct Area { int x,y,w,h; bool ts; };
inline std::vector<Area> areas(Picture &pic,CompID c,int scope)
{
  const auto plane=pic.getRecoBuf().get(c);
  std::vector<Area> result;
  for(const auto *tu:pic.m_cs->tus)
  {
    if(unsigned(c)>=tu->blocks.size() || !tu->blocks[c].valid() || tu->cu->getBdpcmMode(c)!=BdpcmMode::NONE ||
       (isChroma(c) && tu->jointCbCr) || tu->cu->predMode==MODE_PLT)continue;
    const auto &a=tu->blocks[c];if(a.x>=int(plane.width) || a.y>=int(plane.height))continue;
    const bool ts=tu->mtsIdx[c]==MtsType::SKIP && TU::getCbf(*tu,c);
    if(!(scope&(ts?1:2)))continue;
    result.push_back({a.x,a.y,std::min<int>(a.width,plane.width-a.x),std::min<int>(a.height,plane.height-a.y),ts});
  }
  std::sort(result.begin(),result.end(),[](const Area&a,const Area&b){return a.y!=b.y?a.y<b.y:a.x<b.x;});
  for(size_t i=1;i<result.size();++i)
    CHECK(result[i-1].x==result[i].x && result[i-1].y==result[i].y,"R33 duplicate canonical leaf");
  return result;
}
struct Action { int d=0; int64_t distortion=0,score=std::numeric_limits<int64_t>::min()/2; };
struct Choices { Action unit,full; };
struct Bin { int n=0;int64_t error=0; };
template<class Original> Choices choice(const CPelBuf &rec,Original org,const Area &area,int lo,int hi,int64_t lambda)
{
  Choices out;
  int maxErr[2]{},minX=hi,maxX=lo;
  int64_t sumError=0;
  for(int y=area.y;y<area.y+area.h;++y)for(int x=area.x;x<area.x+area.w;++x)
  {
    const int v=rec.at(x,y),e=org(x,y)-v;
    minX=std::min(minX,v);maxX=std::max(maxX,v);sumError+=e;
    maxErr[0]=std::max(maxErr[0],-e);maxErr[1]=std::max(maxErr[1],e);
  }
  const int n=area.w*area.h;
  const auto consider=[&](int sign,int m,int64_t loss)
  {
    const int64_t gain=-scale*loss-lambda*ampBits(m);
    const auto take=[&](Action &v)
    {
      if(gain>v.score || (gain==v.score && (m<std::abs(v.d) || (m==std::abs(v.d) && sign*m<v.d))))
        v={sign*m,loss,gain};
    };
    take(out.full);if(m==1)take(out.unit);
  };
  for(int s=0;s<2;++s)
  {
    const int sign=2*s-1,limit=std::max(1,std::min(hi-lo,maxErr[s]));
    const int minRoom=sign>0?hi-maxX:minX-lo;
    const int64_t error=sign*sumError;
    if(minRoom>=limit)
    {
      for(int band=1;band<=limit;band*=2)
      {
        const int end=std::min(limit,2*band-1);
        const int m=int(std::clamp<int64_t>(error/n,band,end));
        const auto eval=[&](int t){consider(sign,t,int64_t(n)*t*t-2*error*t);};
        eval(m);if(m<end)eval(m+1);
      }
    }
    else
    {
      std::vector<Bin> saturated(limit);
      for(int y=area.y;y<area.y+area.h;++y)for(int x=area.x;x<area.x+area.w;++x)
      {
        const int v=rec.at(x,y),room=sign>0?hi-v:v-lo;
        CHECK(room<0,"R33 sample outside final clip range");
        if(room<limit){++saturated[room].n;saturated[room].error+=sign*(org(x,y)-v);}
      }
      int active=n;int64_t e=error,loss=0;
      for(int m=1;m<=limit;++m)
      {
        active-=saturated[m-1].n;e-=saturated[m-1].error;
        loss+=int64_t(active)*(2*m-1)-2*e;consider(sign,m,loss);
      }
    }
  }
  return out;
}
struct Max { int64_t value;int index; };
inline Max strongest(Max a,Max b)
{ return a.value!=b.value ? (a.value>b.value?a:b) : (a.index<b.index?a:b); }
class RangeMax
{
public:
  explicit RangeMax(int n)
  {
    while(m_size<n)m_size*=2;
    m_tree.assign(2*m_size,{std::numeric_limits<int64_t>::min()/2,std::numeric_limits<int>::max()});
  }
  void put(int i,Max a)
  {
    m_tree[i+=m_size]=a;
    while(i>1){i/=2;m_tree[i]=strongest(m_tree[2*i],m_tree[2*i+1]);}
  }
  Max get(int l,int r) const
  {
    Max v{std::numeric_limits<int64_t>::min()/2,std::numeric_limits<int>::max()};
    for(l+=m_size,r+=m_size+1;l<r;l/=2,r/=2)
    {
      if(l&1)v=strongest(v,m_tree[l++]);
      if(r&1)v=strongest(v,m_tree[--r]);
    }
    return v;
  }
private:
  int m_size=1;std::vector<Max> m_tree;
};
struct Selected { int index,d; };
struct Plan
{
  std::vector<Selected> entries;
  int64_t score=0,distortion=0;
  unsigned bits=0,amp=0,gap=0;
};
inline Plan solve(const std::vector<Action>& choices,int64_t lambda,bool check=false)
{
  const int n=int(choices.size());
  RangeMax tree(n+1);tree.put(0,{0,0});
  std::vector<int> prev(n+1);std::vector<int64_t> best(n+1,0);
  Max last{0,0};
  for(int i=1;i<=n;++i)
  {
    Max edge{std::numeric_limits<int64_t>::min()/2,std::numeric_limits<int>::max()};
    for(int width=1,h=0;width<=i;width*=2,++h)
    {
      auto v=tree.get(std::max(0,i-2*width+1),i-width);
      v.value-=lambda*(2+2*h);edge=strongest(edge,v);
    }
    if(check && (i<=32 || i==n))
    {
      Max raw{best[0]-lambda*edgeBits(i),0};
      for(int j=1;j<i;++j)raw=strongest(raw,{best[j]-lambda*edgeBits(i-j),j});
      CHECK(raw.value!=edge.value || raw.index!=edge.index,"R33 dyadic maximum differs from exhaustive predecessor search");
    }
    prev[i]=edge.index;best[i]=edge.value+choices[i-1].score;
    tree.put(i,{best[i],i});last=strongest(last,{best[i],i});
  }
  Plan result;result.score=last.value;
  for(int i=last.index;i;i=prev[i])
  {
    const auto &v=choices[i-1];result.entries.push_back({i-1,v.d});result.distortion+=v.distortion;
    result.amp+=ampBits(std::abs(v.d));result.gap+=edgeBits(i-prev[i]);
  }
  std::reverse(result.entries.begin(),result.entries.end());
  result.bits=result.amp+result.gap;
  CHECK(result.score!=-result.distortion*scale-lambda*result.bits,"R33 trace does not attain selected cost");
  return result;
}
}
