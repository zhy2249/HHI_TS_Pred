#pragma once
#include "CommonLib/E11Frontier.h"
#include "CommonLib/TrQuant.h"
#include "CommonLib/Contexts.h"
#include "CABACWriter.h"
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
// A private local syntax estimate for each path. The outgoing estimator state
// is never shared by two competing paths. Clip/filter and future effects are
// left to the actual encoder's mode decision.
struct Work {
   BitEstimator_Std engine;
   CABACWriter writer{engine,nullptr};
   Pel recon[MAX_TB_SIZEY*MAX_TB_SIZEY];
};
inline void settle(TrQuant&tr,TransformUnit&tu,CompID c,TCoeff &sum,const Ctx&ctx,const std::vector<Pel>*lut,
                    const CPelBuf& target,const QpParam&qp){
 auto &f=frontier();
 if(!f.active)return;
 f.active=false;
 if(f.shadow)stats().queries++;
 if(!sum||!f.count)return;
 if(f.shadow){stats().eligible++;stats().count+=f.count;}
 const auto &area=tu.blocks[c];
 static thread_local Work worker;
 const double scale=double(1u<<SCALE_BITS)/tr.getLambda();
 struct Cost{int64_t sse,bits;};
 auto measure=[&](){
    bool predicted=tr.prdCoeffSigns(tu,c,lut);
    auto &writer=worker.writer;
    writer.getCtx()=ctx;
    writer.resetBits();
    CUCtx cuCtx;
    cuCtx.isDQPCoded=true;cuCtx.isChromaQpAdjCoded=true;
    writer.residual_coding_last(tu,c,&cuCtx);
    writer.residual_coding_coef(tu,c,&cuCtx);
    writer.residual_coding_sign(tu,c);
    auto bits=int64_t(writer.getEstFracBits());
    int64_t d=0;
    PelBuf rec(worker.recon,area);
    tr.invTransformNxN(tu,c,rec,qp,predicted);
    for(unsigned y=0;y<area.height;y++)
       for(unsigned x=0;x<area.width;x++){
          const int v=int(target.at(x,y))-int(rec.at(x,y));d+=int64_t(v)*v;
       }
    return Cost{d,bits};
 };
 auto *q=tu.getCoeffs(c).buf;
 auto initial=measure();double improvement=0;
 int win=-1;
 for(int j=0;j<f.count;j++){
    const auto&o=f.pool[j];o.apply(q,true);
    auto v=measure();o.apply(q,false);
    if(f.shadow)stats().visits++;
    double delta=double(initial.sse-v.sse)*scale+double(initial.bits-v.bits);
    if(delta>improvement){win=j;improvement=delta;}
 }
 if(win<0)return;
 auto &u=f.pool[win];
 if(f.shadow){auto&a=stats();a.wins++;a.gap+=u.margin;a.bill+=improvement+u.margin;a.net+=improvement;}
 else{u.apply(q,true);sum+=u.diff;}
}
}
