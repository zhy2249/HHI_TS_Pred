#pragma once
#include "CommonLib/UnitTools.h"
#include "CommonLib/TrQuant.h"
#include "CommonLib/CodingStructure.h"
#include <map>
#include <array>
#include <cstdio>
#include <tuple>
#include <vector>
namespace shadow7{
struct Unit{int id,poc,x,y,w,h,qp,intra,mts,models,sbt,nst; std::vector<Pel> U;std::vector<TCoeff> Q;};
using Key=std::tuple<int,int,int>;
struct Check{
 std::map<Key,Unit> all; FILE*fp=nullptr;
 Check(){
  FILE*f=std::fopen("check.dat","rb");fp=std::fopen("oracle.csv","w");
  if(!f||!fp)std::abort();
  std::fprintf(fp,"id,poc,intra,bif,lambda,variant,sse,sb\n");
  int32_t c[12];
  while(std::fread(c,4,12,f)==12){
   Unit t{c[0],c[1],c[2],c[3],c[4],c[5],c[6],c[7],c[8],c[9],c[10],c[11],{},{}};
   int n=t.w*t.h; t.Q.resize(n);t.U.resize(n*(t.models+1));
   if(std::fread(t.Q.data(),4,n,f)!=size_t(n)||std::fread(t.U.data(),2,t.U.size(),f)!=t.U.size())std::abort();
   if(!all.emplace(Key{t.poc,t.x,t.y},std::move(t)).second)std::abort();
  }
  std::fclose(f);
 }
 Unit*lookup(TransformUnit &tu,const CPelBuf&pred,const CPelBuf&res,const QpParam&qp,int intra,const std::vector<Pel>*lut){
    const auto&b=tu.blocks[COMP_Y];
    auto it=all.find({tu.cs->slice->m_poc,b.x,b.y});if(it==all.end())return nullptr;
    auto&t=it->second;int n=t.w*t.h;
    if(t.w!=int(b.width)||t.h!=int(b.height)||t.qp!=qp.Qp(false)||t.intra!=intra||t.mts!=int(tu.mtsIdx[COMP_Y])||t.sbt!=int(tu.cu->sbtInfo)||t.nst!=int(TU::getNstIdx(tu,COMP_Y)))return nullptr;
    auto q=tu.getCoeffs(COMP_Y);
    for(int i=0,j=0;j<t.h;j++)for(int x=0;x<t.w;x++,i++){
      int v=pred.at(x,j);if(lut)v=(*lut)[std::clamp(v,0,1023)];
      if(q.at(x,j)!=t.Q[i]||v!=t.U[i]||res.at(x,j)!=t.U[n+i])return nullptr;
    }
    return &t;
 }
 void emit(Unit&u,bool b,double l,int j,Distortion fee){
    std::fprintf(fp,"%d,%d,%d,%d,%.17g,%d,%llu,%d\n",u.id,u.poc,u.intra,int(b),l,j,(unsigned long long)fee,u.sbt);
 }
};
inline Check&watch(){static Check a;return a;}
}
