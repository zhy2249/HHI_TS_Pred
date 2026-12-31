#if JVET_BJUT_ATG_E10
#include "ERFields.h"
#include "NL4Data.inl"
namespace e10 {
namespace {
#include "EROdds.h"
inline unsigned nl4Sum(unsigned raw, const uint16_t* x, const NL4Head &h) {
  int d=0;
  for(int i=h.first;i<h.first+h.n;i++){
    const auto &w=nl4Tables[i];
    unsigned addr=0;
    for(unsigned b=0;b<6;b++) addr |= unsigned(x[w.index[b]]<=w.ceiling[b])<<b;
    d+=w.value[addr];
  }
  if(h.precision==0)
    return oddsRow(raw,std::clamp(d*int(h.mul)+194*int(h.div),0,384*int(h.div))/(4*int(h.div)));
  const int unit=64*int(h.div),shift=3*int(h.precision);
  const int a=std::clamp(d*int(h.mul)*int(h.precision)+unit/2+unit*shift,0,2*unit*shift);
  const uint64_t num=uint64_t(nl4Ratio[a/unit])*(2*raw+1);
  return unsigned((num<<9)/(num+1048576ULL*(1023-2*raw)));
}
}
unsigned State::additive(unsigned,unsigned c,unsigned raw,const BinProbModel_Std&m)const {
  const unsigned b=(c<750||(c>=1125&&c<1164))?0:(c<789||c>=1164)?1:2;
  const unsigned origin=mode%100>70?mode/100*100+63:mode;
  const unsigned head0=nl4Index[origin];
  const unsigned idx=head0+b;
  uint16_t x[ER_DIM];
  gather(*this,int(c),int(raw),m,x);
  return nl4Sum(raw,x,nl4Heads[idx]);
}
}
#endif
