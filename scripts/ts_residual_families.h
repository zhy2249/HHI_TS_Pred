#pragma once
#include "CommonLib/Contexts.h"
#include <vector>

// Ordered TS and ordinary families of the regular residual bin model.
inline std::vector<int> tsResidualFamilies()
{
  std::vector<int> classes(ContextSetCfg::NumberOfContexts,-1);
    auto set=[&](CtxSet s,int f){for(unsigned i=s.Offset;i<s.Offset+s.Size;++i){
      CHECK(classes.at(i)!=-1,"overlapping residual contexts");classes.at(i)=f;}};
    set(Ctx::TsSigCoeffGroup,0);set(Ctx::TsSigCoeffGroupCtxSetSwitch,0);
    set(Ctx::TsSigFlag,1);set(Ctx::TsSigFlagCtxSetSwitch,1);
    set(Ctx::TsParFlag,2);set(Ctx::TsParFlagCtxSetSwitch,2);
    set(Ctx::TsLrg1Flag,3);set(Ctx::TsLrg1FlagCtxSetSwitch,3);
    set(Ctx::TsGtxFlag,4);set(Ctx::TsGtxFlagCtxSetSwitch,4);
    set(Ctx::TsResidualSign,5);set(Ctx::TsResidualSignCtxSetSwitch,5);
    for(int c=0;c<2;++c)
    {
      int p=6+6*c;set(Ctx::SigCoeffGroup[c],p);set(Ctx::SigCoeffGroupCtxSetSwitch[c],p);
      for(int i=c;i<6;i+=2){set(Ctx::SigFlag[i],p+1);set(Ctx::SigFlagNST[i],p+1);set(Ctx::SigFlagCtxSetSwitch[i],p+1);}
      constexpr int k[4]={3,1,2,4}; // Native ctxMapping for gt1,gt2,gt3,gt4+.
      for(int i=0;i<4;++i){int j=2*i+c,f=p+1+k[i];set(Ctx::GtxFlag[j],f);set(Ctx::GtxFlagNST[j],f);set(Ctx::GtxFlagCtxSetSwitch[j],f);}
    }
  return classes;
}
