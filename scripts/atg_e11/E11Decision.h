#pragma once
#include "CommonLib/E11Frontier.h"
#include "CommonLib/TrQuant.h"
#include "CommonLib/Contexts.h"
namespace E11 {
struct Audit {
  long long queries=0,eligible=0,count=0,wins=0,visits=0;
  double gap=0,bill=0,net=0;
  ~Audit(){
     if(queries)std::printf("E11Audit queries=%lld eligible=%lld choices=%lld evaluated=%lld wins=%lld gap=%.9f credit=%.9f net=%.9f\n",queries,eligible,count,visits,wins,gap/32768,bill/32768,net/32768);
  }
};
inline Audit& stats(){static thread_local Audit a;return a;}
inline void begin(const TransformUnit&tu,CompID c){
  auto &f=frontier();f.count=0;
  f.active=policy()>0&&c==COMP_Y&&!tu.noResidual&&tu.cs->slice->m_depQuantEnabledIdc==1&&
      !tu.cs->slice->m_signDataHidingEnabledFlag&&tu.mtsIdx[c]==MtsType::DCT2_DCT2&&TU::getDelayedSignCoding(tu,c);
  f.shadow=policy()==2;
}
// Only the entropy estimate for the first predicted signs is replaced. No search-state commits.
inline void settle(TrQuant&tr,TransformUnit&tu,CompID c,TCoeff &sum,const Ctx&ctx,const std::vector<Pel>*lut){
 auto &f=frontier();
 if(!f.active)return;
 f.active=false;
 if(f.shadow)stats().queries++;
 if(sum==0||!f.count)return;
 if(f.shadow){stats().eligible++;stats().count+=f.count;}
 auto&store=static_cast<const CtxStore<BinProbModel_Std>&>(ctx);
 const auto &sig=Ctx::SignPredFlag[to_underlying(toChannelType(c))];
 const bool intra=CU::isIntra(*tu.cu);
 auto credit=[&](){
   if(!tr.prdCoeffSigns(tu,c,lut))return int64_t(0);
   const int n=std::min<int>(tu.maxNumPredSigns(c),tu.numPredAreaSigns[c]&65535);
   const int large=std::min<int>(n,tu.numPredAreaSigns[c]>>16);
   const auto *flags=tu.getSignsPredArea(c);
   auto gt=store[sig(intra?1:3)],eq=store[sig(intra?0:2)];
   int64_t v=int64_t(n)<<15;
   for(int j=0;j<n;j++){
      auto &m=j<large?gt:eq;
      v-=int64_t(m.estFracBits(flags[j]));m.update(flags[j]);
   }
   return v;
 };
 auto* q=tu.getCoeffs(c).buf;
 const auto base=credit();
 int win=-1;int64_t top=0;
 for(int i=0;i<f.count;i++){
    const auto&o=f.pool[i];
    if(base+o.margin>=(int64_t(tu.maxNumPredSigns(c))<<15))continue;
    o.apply(q,true);
    auto delta=credit()-base-o.margin;
    o.apply(q,false);
    if(f.shadow)stats().visits++;
    if(delta>top){top=delta;win=i;}
 }
 if(win<0)return;
 const auto &u=f.pool[win];
 if(f.shadow){auto&s=stats();++s.wins;s.gap+=u.margin;s.bill+=top+u.margin;s.net+=top;}
 else{u.apply(q,true);sum+=u.diff;}
 // The caller always recomputes the sign flags and dequantized coefficients of the selected candidate.
}
}
