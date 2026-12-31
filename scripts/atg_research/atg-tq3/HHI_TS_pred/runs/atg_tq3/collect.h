#pragma once
#include "CommonLib/TrQuant.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Contexts.h"
#include "CommonLib/ContextModelling.h"
#include <array>
#include <map>
#include <vector>
#include <cstdio>
#include <cmath>
namespace fold {
struct Choice{int last=-1;int64_t val=0;TCoeff q[1024]{};};
inline thread_local Choice leaf[4];

void solve(TransformUnit&,const CCoeffBuf&,const QpParam&,double,const Ctx&);
using Key=std::tuple<int,int,int>;
inline Key id(const TransformUnit&tu){const auto& b=tu.blocks[COMP_Y];return {tu.cs->slice->m_poc,b.x,b.y};}
inline std::map<Key,Ctx> entries;
inline bool eligible(const TransformUnit&tu){
 auto &s=*tu.cs->slice;auto&b=tu.blocks[COMP_Y];
 return b.width>=4&&b.width<=32&&b.height>=4&&b.height<=32&&s.m_depQuantEnabledIdc==1&&
  !s.m_explicitScalingListUsed&&!s.m_signDataHidingEnabledFlag&&s.m_sps->m_bitDepths[ChannelType::LUMA]==10;
}
inline void capture(TransformUnit&tu,CompID c,const Ctx&ctx){
 if(c==COMP_Y&&eligible(tu))entries[id(tu)]=ctx;
}
}
namespace fold {
inline thread_local TCoeff *add=nullptr;
inline void synth(CoeffBuf buf,CompID c){
 if(add&&c==COMP_Y){
   for(int y=0,i=0;y<int(buf.height);y++)for(int x=0;x<int(buf.width);x++,i++)
     buf.at(x,y)=std::clamp<int>(buf.at(x,y)+add[i],-32768,32767);
 }
}
inline double realPrice(const TransformUnit&tu){
 static std::map<Key,double> rate;
 if(rate.empty()){
   FILE *file=fopen("lam.txt","r");if(!file)abort();
   int p,x,y;double val;
   while(fscanf(file,"%d%d%d%lf",&p,&x,&y,&val)==4)rate[Key{p,x,y}]=val;
   fclose(file);
 }
 return rate.at(id(tu));
}
}
