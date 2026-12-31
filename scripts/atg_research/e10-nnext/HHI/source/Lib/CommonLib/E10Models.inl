#if JVET_BJUT_ATG_E10
#include "ERFields.h"
#include "NL1Data.inl"
namespace e10 {
namespace {
#include "EROdds.h"
inline unsigned nl1Sum(unsigned raw, const uint16_t* x, const NL1Head &h) {
  int d=0;
  for(int i=h.first;i<h.first+h.n;i++){
    const auto &w=nl1Tables[i];
    unsigned addr=0;
    for(unsigned b=0;b<6;b++) addr |= unsigned(x[w.index[b]]<=w.ceiling[b])<<b;
    d+=w.value[addr];
  }
  if(h.precision==0)
    return oddsRow(raw,std::clamp(d*int(h.mul)+194*int(h.div),0,384*int(h.div))/(4*int(h.div)));
  const int unit=64*int(h.div),shift=3*int(h.precision);
  const int a=std::clamp(d*int(h.mul)*int(h.precision)+unit/2+unit*shift,0,2*unit*shift);
  const uint64_t num=uint64_t(nl1Ratio[a/unit])*(2*raw+1);
  return unsigned((num<<9)/(num+1048576ULL*(1023-2*raw)));
}
}
unsigned State::additive(unsigned g,unsigned c,unsigned raw,const BinProbModel_Std&m)const {
  const unsigned b=g<6?g:g==9?(c<170?6:7):unsigned(11+std::clamp(int(a.kind)-1,0,2));
  const unsigned origin=mode%100>70?mode/100*100+63:mode;
  CHECK(!acquisition[origin],"NL1 model missing");
  const unsigned head0=nl1Index[origin];
  const unsigned idx=head0+b-(g==2?2:g<=5?3:g==9?6:11);
  uint16_t x[ER_DIM];
  gather(*this,int(c),int(raw),m,x);
  return nl1Sum(raw,x,nl1Heads[idx]);
}
}
#endif
