#pragma once
#include "Contexts.h"
#include "TsTemporalEvidence.h"
#include <array>
#include <cstdint>
namespace TsTemporalOnline
{
constexpr std::array<int,7> shifts={0,-32,32,-64,64,-128,128};
using Bank=std::array<int64_t,7>;
struct Lookup
{
  std::array<uint16_t,7> row{};
  std::array<std::array<int32_t,7>,2> advantage{};
};
struct Prices : private ProbModelTables
{
  static int64_t price(unsigned row,unsigned bit){return m_binFracBits[row].intBits[bit];}
  static const Lookup &at(unsigned row)
  {
    static const auto all=[](){
      std::array<Lookup,512> tables{};
      for(unsigned j=0;j<512;++j)for(unsigned k=0;k<shifts.size();++k){
        const unsigned p=2*j+1,num=p*(256+shifts[k]),den=num+(1024-p)*(256-shifts[k]);
        const unsigned q=unsigned((uint64_t(32768)*num+den/2)/den);
        const unsigned nxt=(q<1?1:q>32767?32767:q)>>6;
        auto &t=tables[j];t.row[k]=uint16_t(nxt);
        for(unsigned b=0;b<2;++b)t.advantage[b][k]=int32_t(price(j,b)-price(nxt,b));
      }
      return tables;
    }();
    return all[row];
  }
};
// 25 bits of Q15 evidence in steps of 1/128 bit, rounded as in the
// original predictor. The last half-step below the cutoff still has mass 1.
inline constexpr unsigned massCutoff = 25 * 32768;
constexpr auto makeMassTable()
{
  std::array<uint32_t, massCutoff / 256 + 1> values{};
  for (unsigned index = 0; index < values.size(); ++index)
  {
    const unsigned octave = (index + 127) / 128;
    const unsigned m = TsTemporalEvidence::mantissa[(128 - index % 128) % 128];
    values[index] = octave ? (m + (1u << (octave - 1))) >> octave : m;
  }
  return values;
}
inline constexpr auto massTable = makeMassTable();

inline unsigned mass(int64_t best,int64_t value)
{
  // best >= value. Unsigned subtraction handles the full signed score range.
  const uint64_t gap = uint64_t(best) - uint64_t(value);
  return gap >= massCutoff ? 0 : massTable[(gap + 128) / 256];
}
inline unsigned forecast(const Bank &bank,const Lookup &t)
{
  auto best=bank[0];for(unsigned k=1;k<bank.size();++k)if(bank[k]>best)best=bank[k];
  uint64_t weight=0,total=0;unsigned used=0,last=0;
  for(unsigned k=0;k<bank.size();++k){
    const unsigned w=mass(best,bank[k]);if(!w)continue;
    ++used;last=t.row[k];weight+=w;total+=uint64_t(w)*(64*t.row[k]+32);
  }
  // Quantized mass is exactly zero for the other hypotheses in this case.
  return used==1?last:unsigned((total+weight/2)/weight)>>6;
}
inline unsigned combine(unsigned a,unsigned b,int64_t evidence)
{
  if(a==b)return a;
  const uint64_t weight=TsTemporalEvidence::weight(evidence);
#if JVET_BJUT_TS_R92
  return TsTemporalEvidence::blend(a,b,weight);
#else
  constexpr uint64_t W=uint64_t(1)<<24;
  return unsigned((((W-weight)*(64*a+32)+weight*(64*b+32)+W/2)/W)>>6);
#endif
}
inline void update(Bank &b,const Lookup &t,unsigned bit)
{
  for(unsigned k=1;k<b.size();++k)b[k]=TsTemporalEvidence::advance(b[k],t.advantage[bit][k]);
}
}
