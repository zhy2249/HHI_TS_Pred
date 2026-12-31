#pragma once
#include <array>
#include <cstdint>
#include <algorithm>
#include <cassert>
namespace mapped24 {
struct Pair{uint16_t m,n;};
inline constexpr auto odds=[](){
 std::array<Pair,49> b{};
 for(int i=0;i<=48;i++)b[i]={e10::oddsRatio[48+i].num,e10::oddsRatio[48+i].den};
 return b;
}();
inline constexpr auto seeds=[](){
 std::array<uint16_t,16>s{};
 for(int i=0;i<16;i++)s[i]=((1u<<21)+(33+2*i)/2)/(33+2*i);
 return s;
}();
struct Ratio{
 unsigned n,d;
 inline unsigned low()const{
  const unsigned k=31-__builtin_clz(d);
  const unsigned a=seeds[(d>>(k-4))&15];
  const uint64_t b=(uint64_t(a)*d+((1u<<k)-1))>>k;
  const unsigned z=unsigned((uint64_t(a)*((1u<<17)-b))>>16);
  return unsigned((uint64_t(n)*z)>>(k+7));
 }
 inline unsigned eval()const{
  const auto q=low();
  return q+((uint64_t(q)+1)*d<=(uint64_t(n)<<9));
 }
};
static inline Ratio parts(int u,int k){
 const int m=k<0?-k:k;
 const int extra=m>48;
 auto a=odds[m-48*extra];
 unsigned up=unsigned(a.m)<<(extra*3),dn=a.n;
 unsigned x=(2*u+1)*(k<0?dn:up);
 unsigned y=(1023-2*u)*(k<0?up:dn);
 return {x,x+y};
}
static inline int row(int u,int k){
 if(!k)return u;
 if(u==512){
  if(k<0)return 511-int(parts(256,-k).eval());
  u=256;
 }
 return int(parts(u,k).eval());
}
}
