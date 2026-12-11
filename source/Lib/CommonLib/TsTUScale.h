// R27: one bit of latent TU-scale uncertainty, competing against the native model.
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>

namespace TsTUScale
{
constexpr uint64_t Q=32768,W=16777216;
constexpr unsigned divide(uint64_t num,uint64_t den){return unsigned((num+den/2)/den);}
constexpr unsigned unit(unsigned raw){return (raw&~63u)+32;}
struct Entry { unsigned p,low,high,firstWeight; };
constexpr std::array<Entry,512> table()
{
  std::array<Entry,512> out{};
  for(unsigned i=0;i<out.size();++i)
  {
    const unsigned p=64*i+32;
    out[i]={p,std::max(1u,divide(p*Q,2*Q-p)),std::min(unsigned(Q-1),divide(2*p*Q,Q+p)),
            divide(W*(Q+p),3*Q)};
  }
  return out;
}
inline constexpr auto prior=table();

inline unsigned choose(unsigned raw,unsigned q) {return (raw>>6)==(q>>6)?raw:q;}
inline uint64_t mass(uint64_t w,unsigned a,unsigned b) {return (W-w)*a+w*b;}
inline unsigned mean(unsigned w,unsigned a,unsigned b){return divide(mass(w,a,b),W);}
inline unsigned update(unsigned w,unsigned a,unsigned b,unsigned value)
{
  if(!value){a=unsigned(Q)-a;b=unsigned(Q)-b;}
  return std::clamp(divide(uint64_t(w)*b*W,mass(w,a,b)),1u,unsigned(W-1));
}

struct Trial { unsigned raw,local,final,inner,outer; bool first; };
struct Family
{
  unsigned inner=0,outer=W/2;
  void resetTU(){inner=0;}
  void resetStream(){inner=0;outer=W/2;}
  Trial enter(unsigned raw) const
  {
    const auto &e=prior[raw>>6];
    const unsigned w=inner?inner:e.firstWeight;
    const unsigned local=inner?choose(raw,mean(w,e.low,e.high)):raw;
    return {raw,local,choose(raw,mean(outer,e.p,unit(local))),w,outer,!inner};
  }
  void accept(const Trial &t,unsigned bit)
  {
    const auto &e=prior[t.raw>>6];
    inner=update(t.inner,e.low,e.high,bit);
    outer=update(t.outer,e.p,unit(t.local),bit);
  }
};
} // namespace TsTUScale
