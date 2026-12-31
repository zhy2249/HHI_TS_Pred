#pragma once
#include <cstdio>
#include <cstdlib>
namespace e104 {inline unsigned regIndex=0,ordinal=0;}
template<class Seq> inline void recordSamples(const Seq& groups){
 static FILE *file=std::fopen(std::getenv("E104_ABOVE"),"wb");
 for(const auto &s:groups)
  for(int i=0;i<s.count;i++){
   unsigned v[]={e104::ordinal,e104::regIndex,2u*unsigned(s.ctxId)+unsigned(s.bin(i))};
   if(!file||std::fwrite(v,sizeof(v),1,file)!=1)std::abort();
  }
}
