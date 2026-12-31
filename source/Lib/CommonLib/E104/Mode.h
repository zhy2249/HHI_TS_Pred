#pragma once
#include "CommonLib/CommonDef.h"
#include "Model.h"
#include <cstdlib>
#include <cstring>
namespace e104 {
constexpr unsigned limit=JVET_BJUT_ATG_E104;
inline unsigned code(unsigned m){return m==1 && limit ? modelId:0;}
inline unsigned fromCode(unsigned w){return w==modelId && limit ? 1u:0u;}
inline int encoderMode(){
  for(const char *k:{"HHI_ATG_E81","HHI_ATG_E82","HHI_ATG_E83","HHI_ATG_E84","HHI_ATG_E85","HHI_ATG_E9","HHI_ATG_E10","HHI_ATG_E101","HHI_ATG_E102","HHI_ATG_E103"})
     if(std::getenv(k))return -1;
  const auto *x=std::getenv("HHI_ATG_E104");
  return !x?int(limit):!std::strcmp(x,"0")?0:limit&&!std::strcmp(x,"1")?1:-1;
}
inline int priceMode(){
  static const int cached=[](){
    const auto *s=std::getenv("HHI_ATG_E104_RDO");
    if(!s)return encoderMode()==1?int(JVET_BJUT_ATG_E104_RDO):0;
    if(*s<'0'||*s>'4'||s[1]||(*s!='0'&&encoderMode()!=1))return -1;
    return *s-'0';
  }();
  return cached;
}
}
