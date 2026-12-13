#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Reshape.h"
#include <array>
#include <cstdio>
#include <map>
#ifdef TS_R48_WIRE
#include "CommonLib/TsSignMarginTable.h"
#ifdef TS_R72_RELATIVE
#include "CommonLib/TsRelativeSign.h"
#endif
#endif
namespace TsR48
{
constexpr int span=2*SIGN_PRED_MAX_BUF_SIZE, patterns=1<<SIGN_PRED_MAX_NUM;
inline int bucket(uint64_t a,uint64_t b){return a?1+int(15*a/(a+b)):0;}
struct Research
{
  std::array<std::array<int,span>,patterns> error{};
  std::map<std::array<int,6>,std::array<uint64_t,2>> hist;
  std::map<std::array<int,3>,std::array<uint64_t,5>> summary;
  std::array<unsigned,32> sampled{};
  std::map<unsigned,size_t> previous;
  int firstSample=0,lastSample=0,lastPoc=-1;
  template<class Border> void score(unsigned id,int first,int last,const Border &border,const Pel *r,bool scaled,int16_t s,Pel maxVal)
  {
    firstSample=first;lastSample=last;
    for(int j=first;j<last;++j)error[id][j]=std::abs(border[j]-(scaled?Reshape::scalePel(r[j],s,maxVal):r[j]));
  }
  template<class Costs> void observe(const TransformUnit &tu,CompID c,unsigned mag,unsigned from,unsigned len,
        const Costs &cost,unsigned raw,unsigned bit,unsigned price,unsigned ctx,size_t ordinal)
  {
#ifdef TS_R96_ORDERED
    // Reusing the Current snapshots requires stable sign order for each
    // individual context. Cross-context swaps are allowed.
    const auto prior = previous.find(ctx);
    CHECK(prior!=previous.end() && prior->second>=ordinal,"non-stable sign context in R96 replay");
    previous[ctx]=ordinal;
#endif
    const auto begin=cost.begin()+from,mid=begin+len/2,end=begin+len;
    auto lw=*std::min_element(begin,mid),hw=*std::min_element(mid,end);
    auto better=std::min(lw,hw),worse=std::max(lw,hw);
    unsigned bp=better&(patterns-1),wp=worse&(patterns-1),lo=better>>SIGN_PRED_MAX_NUM,hi=worse>>SIGN_PRED_MAX_NUM;
    uint64_t gap=hi-lo,obs=lastSample-firstSample,power=0,l1=0;
    int64_t total=0;
    for(int j=firstSample;j<lastSample;++j){
      int d=error[wp][j]-error[bp][j];power+=int64_t(d)*d;total+=d;l1+=std::abs(d);
    }
    CHECK(total!=int64_t(gap) || gap>l1 || gap*gap>obs*power,"paired sign-margin accounting mismatch");
    const int f=int(mag>1)+2*int(tu.cu->predMode==MODE_INTRA)+4*int(c!=COMP_Y);
    const int rem=std::min(2,floorLog2(len)-1),poc=tu.cu->slice->m_poc;
    const int simple=int(16*gap/(hi+lo+2)),scale=bucket(2*obs*gap,hi+lo+2),paired=bucket(gap*gap,power);
    const int joint=scale/4+4*(paired/4);
#ifdef TS_R48_WIRE
#ifdef TS_R72_RELATIVE
    const auto &row=TsRelativeSign::offsets[f][rem];const int h=row[simple];
    const auto effective=TsRelativeSign::representative(lo,hi,TsRelativeSign::breaks[f][rem]);
    CHECK(row[effective]!=h,"relative sign transition changed native odds");
    static thread_local std::array<unsigned,24> priceSamples{};
    if(priceSamples[f*3+rem]++<5){
      std::fprintf(stderr,"R72_V %u %u %d %u %d",lo,hi,simple,effective,h);
      for(int v:row)std::fprintf(stderr," %d",v);
      std::fputc('\n',stderr);
    }
#else
    const int h=TsSignMargin::offsets[f][rem][joint];
#endif
    const unsigned one=2*(raw>>6)+1,num=one*(256+h),den=num+(1024-one)*(256-h);
    const unsigned q=std::clamp(unsigned((uint64_t(32768)*num+den/2)/den),1u,32767u);
    TsWire::trace.insert(TsWire::signScope(c==COMP_Y),((q>>6)==(raw>>6))?raw:q,bit);
#endif
#ifdef TS_WIRE_R76
    return;
#endif
    const int group[4]={simple,scale,paired,joint};
    for(int mode=0;mode<4;++mode)++hist[{int(poc!=0),f,rem,mode,group[mode],int(raw>>6)}][bit];
    if(poc!=lastPoc){previous.clear();lastPoc=poc;}
    const auto it=previous.find(ctx);const bool reordered=it!=previous.end() && it->second>=ordinal;
    previous[ctx]=ordinal;auto &v=summary[{poc,f,rem}];++v[0];v[1]+=bit;v[2]+=price;v[3]+=reordered;v[4]+=gap==0;
    const unsigned key=paired/4+4*int(rem>0)+8*bit+16*unsigned(c!=COMP_Y);
    if(sampled[key]++<5){
      std::fprintf(stderr,"R48_V %u %u %d %llu %llu %llu %d %d %d %d",lo,hi,int(obs),(unsigned long long)gap,
          (unsigned long long)l1,(unsigned long long)power,simple,scale,paired,joint);
      for(int j=firstSample;j<lastSample;++j)std::fprintf(stderr," %d",error[wp][j]-error[bp][j]);
      std::fputc('\n',stderr);
    }
  }
  ~Research()
  {
    for(const auto &e:hist){const auto &k=e.first;const auto &v=e.second;
      std::fprintf(stderr,"R48_H %d %d %d %d %d %d %llu %llu\n",k[0],k[1],k[2],k[3],k[4],k[5],
        (unsigned long long)v[0],(unsigned long long)v[1]);}
    for(const auto &e:summary){const auto &k=e.first;const auto &v=e.second;
      std::fprintf(stderr,"R48_P %d %d %d %llu %llu %llu %llu %llu\n",k[0],k[1],k[2],
        (unsigned long long)v[0],(unsigned long long)v[1],(unsigned long long)v[2],(unsigned long long)v[3],(unsigned long long)v[4]);}
  }
};
inline thread_local Research observed;
}
