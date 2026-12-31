#pragma once
#include "CommonLib/UnitTools.h"
#include "CommonLib/TrQuant.h"
#include "CommonLib/CodingStructure.h"
#include <algorithm>
#include <cstdint>

// TQ3-R1, after ordinary DQ and sign recovery. All workspace is local.
// The same primary transform pair defines the synthesis and its correction.
namespace tq3r {
inline int rnd(int64_t a,int b) { return int(a<0?-((-a+b/2)/b):(a+b/2)/b); }
inline int step(int q,int tr,int norm) {
  const int s=7+norm-q/6-tr;
  const int a=g_invQuantScales[norm][q%6];
  return s<0?a*(1<<(-s)):rnd(a,1<<s);
}
inline bool applies(const TransformUnit&tu,CompID id,const QpParam&qp) {
  if(id!=COMP_Y || tu.lastPos[id]<0 || tu.mtsIdx[id]!=MtsType::DCT2_DCT2 ||
     tu.cs->slice->m_depQuantEnabledIdc!=1 || tu.cs->slice->m_explicitScalingListUsed ||
     TU::getNstIdx(tu,id)!=0 || tu.cs->sps->m_bitDepths[ChannelType::LUMA]!=10 ||
     tu.cs->sps->getMaxLog2TrDynamicRange(ChannelType::LUMA)!=15)return false;
  const auto &b=tu.blocks[id];
  const int q=qp.Qp(false)+1;
  return q>=0 && q<=76 && b.width>=4 && b.width<=32 && b.height>=4 && b.height<=32;
}
template<class Analysis>
inline bool recover(const TransformUnit&tu,const QpParam&qp, CoeffBuf coeff,
                    const CPelBuf&residual,Analysis transform, int rule=1){
  const auto&b=tu.blocks[COMP_Y];
  const int w=b.width,h=b.height,n=w*h,q=qp.Qp(false)+1;
  const auto label=tu.getCoeffs(COMP_Y);
  const int gap=step(q,getTransformShift(10,b.size(),15),TU::needsSqrt2Scale(tu,COMP_Y));
  const int cap=gap/4;
  const int a=std::clamp(rnd(3*step(q,0,0),8),1,192),a2=a*a;
  const CPelBuf pred=tu.cs->getPredBuf(b);
  alignas(64) Pel samples[1024],f[1024];
  alignas(64) TCoeff work[1024];
  for(int y=0,i=0;y<h;++y)for(int x=0;x<w;++x,++i){
    samples[i]=Pel(std::clamp(int(pred.at(x,y))+int(residual.at(x,y)),0,1023));
    f[i]=0;
  }
  // Q4 gradients. Only interior edges participate.
  auto pair=[&](int i,int j,int weight){
    const int d=int(samples[j])-int(samples[i]);
    const int v=rnd(int64_t(weight)*a2*d,a2+d*d);
    f[i]+=v;f[j]-=v;
  };
  for(int y=0,i=0;y<h;++y)for(int x=0;x<w;++x,++i){
    if(x+1<w)pair(i,i+1,2);
    if(y+1<h)pair(i,i+w,2);
    if(x+2<w)pair(i,i+2,1);
    if(y+2<h)pair(i,i+2*w,1);
  }
  CoeffBuf t(work,b);
  transform(CPelBuf(f,b),t);
  bool changed=false;
  for(int i=1;i<n;++i){
    const int x=i%w,y=i/w;
    const int level=std::abs(label.at(x,y));
    if(level>1 || (rule==2&&level!=0) || (rule==3&&level!=1))continue;
    const int d=std::clamp(rnd(work[i],rule==4?32:16),-cap,cap);
    if(!d)continue;
    auto&v=coeff.at(x,y);
    v=std::clamp<int>(v+d,-32768,32767);
    changed=true;
  }
  return changed;
}
}
