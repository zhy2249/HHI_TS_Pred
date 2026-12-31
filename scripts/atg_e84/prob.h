#pragma once
#include <smmintrin.h>
namespace Atg84
{
inline constexpr auto weights=[]() {
  std::array<uint32_t,37> v{};
  constexpr unsigned w[]={10,12,16,20,22};
  for(unsigned i=0;i<5;++i)
    for(unsigned j=0;j<5;++j)
      v[8*i+j]=(w[i]+(w[j]<<16)) << unsigned(w[i]+w[j]<=32);
  return v;
}();
template<class M> inline unsigned estimate(const M &model) {
  const auto u=model.getStateUsed();
  const auto a=_mm_cvtsi32_si128(int(unsigned(u.first)+(unsigned(u.second)<<16)));
  const auto w=_mm_cvtsi32_si128(int(weights[model.getAdaptRateWeight()]));
  return unsigned(_mm_cvtsi128_si32(_mm_madd_epi16(a,w)))>>12;
}
inline constexpr auto factors=[]() {
  std::array<uint64_t,20*256> v{};
  for(int i=2;i<=5;++i)for(int j=5;j<=9;++j)for(int k=0;k<256;++k) {
    const int a=std::max(2,i+(k>>4)-7);
    const int b=std::max(2,j+(k&15)-7);
    v[256*(5*(i-2)+j-5)+k]=(65536ull>>i) | ((65536ull>>j)<<16) | ((65536ull>>a)<<32) | ((65536ull>>b)<<48);
  }
  return v;
}();
template<class M> inline void update(M &model,unsigned y) {
  const unsigned x=model.getWinSizes();
  const unsigned i=(x>>4)-2,j=(x&15)-5;
  if (i>=4 || j>=5) {model.updatePath(y);return;}
  const auto s=model.getState();
  const auto w=_mm_cvtsi64_si128(factors[256*(5*i+j)+model.getAdaptRateOffset(y)]);
  const auto mask=_mm_set1_epi16(short(y*32767u));
  const auto v=_mm_set1_epi32(int(unsigned(s.first)+(unsigned(s.second)<<16)));
  const auto z=_mm_xor_si128(v,mask);
  const auto a=_mm_xor_si128(_mm_sub_epi16(z,_mm_mulhi_epu16(z,w)),mask);
  const auto t=uint64_t(_mm_cvtsi128_si64(a));
  model.setState({uint16_t(t),uint16_t(t>>16)});
  model.setStateUsed({uint16_t(t>>32),uint16_t(t>>48)});
}
}
