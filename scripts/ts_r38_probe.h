#pragma once
#include "CommonLib/ContextModelling.h"
#include "CommonLib/TsNonemptySupport.h"
#include <array>
#include <cinttypes>
#include <map>

namespace TsR38
{
inline unsigned band(unsigned x){return unsigned(floorLog2(x));}
struct Row{uint64_t n=0,o=0,p=0,price=0;};
struct Research
{
  int poc=-1,comp=0;unsigned total=0,last=0,a=0,el=0;
  std::map<std::array<unsigned,4>,std::array<unsigned,2>> histogram;
  std::array<Row,9> rows{};std::array<unsigned,18> witness{};
  void flush()
  {
    for(unsigned i=0;i<rows.size();++i)
    {const auto &r=rows[i];if(r.n)std::fprintf(stderr,"R38_C %d %u %u %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
         poc,i/3,i%3,r.n,r.o,r.p,r.price);}
    rows={};
  }
  void begin(const TransformUnit &tu,CompID c,const CoeffCodingContext &g)
  {
    if(poc!=tu.cu->slice->m_poc){flush();poc=tu.cu->slice->m_poc;}
    comp=int(c);total=g.maxNumCoeff();last=g.scanPosLast();el=band(last+1);a=band(total)-el;
  }
  template<class Decoder> unsigned read(Decoder &dec,unsigned id,unsigned s,unsigned kind)
  {
    CHECK(s>last || last>=total,"R38 support index out of bounds");
    const auto &m=static_cast<const CtxStore<BinProbModel_Std>&>(dec.getCtx())[id];
    const unsigned raw=m.state(),idx=raw>>6,b=el-band(s+1);
    const unsigned bit=dec.decodeBin(id);
    const unsigned f=kind+3*unsigned(comp!=0);
    ++histogram[{f,a,b,idx}][bit];
    auto &r=rows[3*comp+kind];++r.n;r.o+=bit;r.price+=TsNonemptySupport::Distribution::price(raw,bit);r.p+=TsNonemptySupport::Distribution::unit(raw);
    unsigned k=3*f+(s==last?0:s==0?1:2);
    if(witness[k]<6)
    {
      ++witness[k];std::fprintf(stderr,"R38_V %u %u %u %u %u %u %u %u\n",total,last,s,a,b,raw,idx,bit);
    }
    return bit;
  }
  ~Research()
  {
    flush();
    for(const auto &it:histogram){const auto &k=it.first;std::fprintf(stderr,"R38_H %u %u %u %u %u %u\n",k[0],k[1],k[2],k[3],it.second[0],it.second[1]);}
  }
};
inline thread_local Research observed;
}
