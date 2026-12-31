#pragma once
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <algorithm>
#include "ERFields.h"
#include "ERForest.inl"
#include "ERLite.inl"
namespace e10 {
namespace {
#include "EROdds.h"
inline int erHead(int g,unsigned c,const State&s) {
 return g<6?g:g==9?(c<170?6:7):g==10?((c<750||(c>=1125&&c<1164))?8:(c<789||c>=1164)?9:10):11+std::clamp(int(s.a.kind)-1,0,2);
}
inline unsigned mapped(unsigned r,int d){
 return oddsRow(r,std::clamp(776+d,0,1536)>>4);
}
#if !defined(ER_SMALL_IMAGE)
template<bool Count> inline unsigned wide(unsigned model,unsigned r,const uint16_t*x,unsigned &tests) {
 const auto &h=models[model];int d=0;
 for(unsigned j=0;j<h.rounds;j++){
   const Node* p=forest+first[h.start+j];
   while(p->field!=65535){
     p+=x[p->field]<=p->cut ? 1:p->right;
     if constexpr(Count)++tests;
   }
   d+=int(p->cut)-32768;
 }
 return mapped(r,d);
}
#endif
}
unsigned State::additive(unsigned g,unsigned c,unsigned raw,const BinProbModel_Std&m)const{
#ifdef ER_AUDIT
 return raw;
#else
 const int j=erHead(int(g),c,*this);
#ifdef ER_SMALL_IMAGE
 return mapped(raw,lite(*this,j,c,raw,m));
#else
 if(mode/10==3)return mapped(raw,lite(*this,j,c,raw,m));
 uint16_t x[ER_DIM];
 gather(*this,c,raw,m,x);
 unsigned unused=0;
 return wide<false>((mode/10-2)*14+j,raw,x,unused);
#endif
#endif
}
}
#ifdef ER_AUDIT
void erRecord(const e10::State&s,unsigned c,unsigned raw,unsigned y,const BinProbModel_Std&m){
 static auto *fp=std::fopen("score.dat","wb");
 const unsigned j=e10::erHead(e10::families[c],c,s);
 uint16_t x[e10::ER_DIM];e10::gather(s,c,raw,m,x);
 uint16_t item[9]={uint16_t(c+2048*y),uint16_t(raw),uint16_t(j)};
 for(int k=0;k<3;k++){
  unsigned count=0;
  unsigned pred=e10::wide<true>(14*k+j,raw,x,count);
  if(pred>511||count>65535)std::abort();
  if(k==1&&e10::mapped(raw,e10::lite(s,j,c,raw,m))!=pred)std::abort();
  item[3+k]=uint16_t(pred);item[6+k]=uint16_t(count);
 }
 if(!fp||std::fwrite(item,sizeof(item),1,fp)!=1)std::abort();
}
#endif
