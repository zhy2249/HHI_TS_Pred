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
inline thread_local int state=0,bit=0;
struct Choice{int last=-1;int64_t val=0;TCoeff q[1024]{};};
inline thread_local Choice leaf[4];
inline int mask(int j){return (state>>((j+1)&1))&1;}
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
