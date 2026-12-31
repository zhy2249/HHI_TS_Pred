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
inline thread_local int mode=0,rate[3]{},center[3]{},step=0;
inline thread_local bool d1=false;
inline thread_local double unit=0;
inline void price(const TransformUnit&tu,const QpParam&qp,double lambda,int u,int n,int e){
  auto &a=tu.blocks[COMP_Y];int tr=getTransformShift(10,a.size(),15);
  int q=qp.Qp(false)+1,norm=TU::needsSqrt2Scale(tu,COMP_Y),shift=7-q/6-tr+norm;
  int scale=g_invQuantScales[norm][q%6];
  auto level=[&](int k){return shift>0?(scale*k+(1<<(shift-1)))>>shift:scale*k*(1<<(-shift));};
  auto f=[&](int k){return ((1024-63/k)*level(k)+(63/k)*level(k+1))>>10;};
  center[0]=center[2]=f(2);center[1]=f(1);step=f(2)-f(1);
  unit=std::ldexp(1.,SCALE_BITS-2*tr+norm)/lambda;
  for(int g=0;g<3;g++){
    int t=g==2?-13:(g==1?5:0);
    int num=mode==0?0:mode==1?-7:mode==2?t-7:mode==3?t-12:mode==4?t+6:0;
    double v=double(step)*num;
    if(mode==5)v=step*(double(t-7)-(n?double(5*u-13*e)/n:0.));
    rate[g]=int(std::llround(v/128.));
  }
}
inline int64_t bias(int g,int x){
  return std::llround(unit*rate[g]*(2.*(center[g]-x)+rate[g]));
}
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
