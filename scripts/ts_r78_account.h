#pragma once
#include "ts_residual_families.h"
#include <array>
#include <cmath>
#include <cstdio>
namespace TsR78
{
enum Family : unsigned { signs,tsLevels,luma,chroma,cbf,skip,other,ep,term,align,count };
struct Coder : public BinEncoder_Std {unsigned range() const{return m_range;}};
inline unsigned family(unsigned id)
{
  static const auto map=[](){
    auto a=tsResidualFamilies();
    for(auto &v:a)v=v<0?other:v<6?tsLevels:v<12?luma:chroma;
    auto assign=[&](CtxSet s,unsigned f){for(unsigned k=s.Offset;k<s.Offset+s.Size;++k)a[k]=int(f);};
    assign(Ctx::SignPredFlag[0],signs);assign(Ctx::SignPredFlag[1],signs);
    assign(Ctx::SkipFlag,skip);assign(Ctx::QtRootCbf,cbf);for(int c=0;c<3;++c)assign(Ctx::QtCbf[c],cbf);
    return a;
  }();
  return unsigned(map.at(id));
}
inline const std::array<int,513> &logs()
{
  static const auto all=[](){
    std::array<int,513> a{};for(unsigned i=1;i<=512;++i)
      a[i]=i%2?int(std::llround(32768*std::log2(double(i)))):a[i/2]+32768;
    return a;
  }();return all;
}
struct Record {unsigned range,bits;};
struct Audit
{
  std::array<std::array<int64_t,6>,count> totals{};
  std::array<std::array<unsigned,2>,count> samples{};
  void reset(){totals={};}
  Record before(Coder &c) const{return {c.range(),c.getNumWrittenBits()};}
  void actual(Coder &c,Record old,unsigned f,unsigned width,unsigned b,unsigned price,
              unsigned maskCount=1,bool bypass=false)
  {
    unsigned n=c.getNumWrittenBits();CHECK(n<old.bits,"native virtual writer moved backwards");
    const unsigned k=n-old.bits,r=c.range();
    CHECK(!r || r>512 || !width || width>512 || !old.range || old.range>512,"outside native range");
    int64_t interval;
    if(bypass){CHECK(r!=old.range || k!=maskCount,"wrong bypass charge");interval=32768LL*k;}
    else{
      CHECK(k>8 || (width<<k)!=r,"normalized interval and virtual writer disagree");
      interval=logs()[old.range]-logs()[width];
    }
    CHECK(interval!=32768LL*k+logs()[old.range]-logs()[r],"integer interval potential does not telescope");
    auto &t=totals.at(f);t[0]+=maskCount;t[1]+=k;t[2]+=price;t[3]+=interval;t[4]+=old.range<256;t[5]=t[5]?std::min<int64_t>(t[5],old.range):old.range;
    if(!bypass && samples[f][old.range<256]++<3)
      std::fprintf(stderr,"R78_V %u %u %u %u %u %u %d %d %d\n",f,old.range,width,k,r,b,logs()[old.range],logs()[width],logs()[r]);
  }
  void finish(unsigned pic,unsigned mask,unsigned written,unsigned range,unsigned totalBytes)
  {
    if(pic==0 && mask==0){
      std::fprintf(stderr,"R78_LOG");for(int z:logs())std::fprintf(stderr," %d",z);std::fputc('\n',stderr);
    }
    int64_t k=0,interval=0;
    for(unsigned f=0;f<count;++f){
      auto &v=totals[f];k+=v[1];interval+=v[3];
      if(v[0])std::fprintf(stderr,"R78_P %u %u %u %lld %lld %lld %lld %lld %lld\n",pic,mask,f,
        (long long)v[0],(long long)v[1],(long long)v[2],(long long)v[3],(long long)v[4],(long long)v[5]);
    }
    CHECK(k!=written || interval!=32768*k+logs()[510]-logs()[range],"picture virtual/interval accounting failed");
    CHECK(8*totalBytes<written || 8*totalBytes-written>16,"unregistered CABAC flush or alignment");
    std::fprintf(stderr,"R78_END %u %u %u %u %u %d %d\n",pic,mask,written,range,totalBytes,logs()[510],logs()[range]);
  }
};
}
