#pragma once
#include "CommonLib/CommonDef.h"
#include <cstdlib>
namespace e10 {
constexpr unsigned limit=JVET_BJUT_ATG_E10 ? 18u : 0u;
constexpr unsigned signature=0x6a00;
inline constexpr char revision[]="A0";
constexpr unsigned code(unsigned m){return m>0&&m<=limit?signature+m:0;}
constexpr unsigned fromCode(unsigned w){return w>signature&&w<=signature+limit?w-signature:0;}
inline int encoderMode(){
  for(const char *x:{"HHI_ATG_E81","HHI_ATG_E83","HHI_ATG_E85","HHI_ATG_E9"}) if(std::getenv(x)) return -1;
  const char *s=std::getenv("HHI_ATG_E10");
  if(!s)return JVET_BJUT_ATG_E10;
  if(*s<'0'||*s>'9'||(*s=='0'&&s[1]))return -1;
  unsigned value=0;
  for(;*s;++s){
    if(*s<'0'||*s>'9')return -1;
    value=value*10+unsigned(*s-'0');
    if(value>limit)return -1;
  }
  return int(value);
}
enum Inputs : unsigned {P=1,H=2,S=4,F=8,A=16,K=32,V=64,R=128,M=256};
inline constexpr unsigned sources[]={
  0,0,0,0,H,P,S,F,V,R,M,A,K,S|F,P|H,V|R|M,P|H|S|F|A|K,P|H|S|F|A|K|V|R|M,P|H|S|F|K|V|R|M
};
inline bool uses(unsigned m,unsigned flags){return (sources[m]&flags)!=0;}
}
