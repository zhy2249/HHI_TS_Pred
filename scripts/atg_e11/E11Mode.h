#pragma once
#include "CommonDef.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
namespace E11 {
inline int policy(){
 static const int selected=[](){
    const char *v=std::getenv("HHI_ATG_E11_POLICY");
    if(!v)return int(JVET_BJUT_ATG_E11?JVET_BJUT_ATG_E11_RD:0);
    if(!*v||v[1]||*v<'0'||*v>'2'||(!JVET_BJUT_ATG_E11&&*v!='0'))return -1;
    return *v-'0';
 }();
 return selected;
}
constexpr char revision[]="Q1";
}
