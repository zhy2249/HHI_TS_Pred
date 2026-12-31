#pragma once
#include "basis_table.h"
#include "CommonLib/TrQuant.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include <algorithm>
#include <array>
#include <cstdint>
#include <stdexcept>
namespace tq2z {
using Plane=std::array<int32_t,1024>;
constexpr int Q=16384;
inline int divide(int64_t x,int64_t y){
  return x<0?-int((-x+y/2)/y):int((x+y/2)/y);
}
inline int cls(int i,int w){return (i&1)+2*((i/w)&1);}
inline void transform(Plane&buf,int w,int h,bool inverse){
  Plane t;
  auto W=lift::dct(w);auto H=lift::dct(h);
  for(int i=0;i<h;i++)for(int a=0;a<w;a++){
    int64_t v=0;
    for(int k=0;k<w;k++)v+=int64_t(buf[i*w+k])*W[inverse?k*w+a:a*w+k];
    t[i*w+a]=divide(v,Q);
  }
  for(int i=0;i<w;i++)for(int a=0;a<h;a++){
    int64_t v=0;
    for(int k=0;k<h;k++)v+=int64_t(t[k*w+i])*H[inverse?k*h+a:a*h+k];
    buf[a*w+i]=divide(v,Q);
  }
}
inline int clipped(int x,int t){return x-std::clamp(x,-t,t);}
inline int closure(int mask){
 switch(mask){case 7:case 11:case 13:case 14:return 15;default:return mask;}
}

// Integer support-conditioned synthesis lift. Only the decoded zero AC slots
// are filled. No changes to the quantization labels or the sign predictor.
inline void reconstruct(const TransformUnit &tu,CompID id,CoeffBuf buf,const QpParam&qp){
  if(id!=COMP_Y||!tu.cs->sps->m_tq2Z1||tu.lastPos[id]<=0||
     tu.mtsIdx[id]!=MtsType::DCT2_DCT2||tu.cs->slice->m_depQuantEnabledIdc!=1||
     tu.cs->slice->m_explicitScalingListUsed||tu.cs->slice->m_signDataHidingEnabledFlag||
     TU::getNstIdx(tu,id)||tu.cs->sps->m_bitDepths[ChannelType::LUMA]!=10||
     tu.cs->sps->getMaxLog2TrDynamicRange(ChannelType::LUMA)!=15)return;
  const auto&b=tu.blocks[id];const int w=b.width,h=b.height,n=w*h;
  auto ok=[](int x){return x==4||x==8||x==16||x==32;};
  if(!ok(w)||!ok(h))return;
  int q=qp.Qp(false)+1;if(q<0)return;
  int alt=TU::needsSqrt2Scale(tu,id),sh=7-q/6-getTransformShift(10,b.size(),15)+alt;
  if(sh< -8||sh>12)return;
  int scale=g_invQuantScales[alt][q%6];
  int t=divide(107019LL*scale*(1<<std::max(0,-sh)),1024LL<<std::max(0,sh));
  Plane a,b2{};int mask=0;
  for(int j=0;j<n;j++){
     a[j]=j?128*buf.at(j%w,j/w):0;
     if(a[j])mask|=1<<cls(j,w);
  }
  int reach=closure(mask);if(!reach)return;
  transform(a,w,h,true);
  bool any=false;
  for(int i=0;i<n;i++){
     auto edge=[&](int j){
       int u=clipped(a[i]-a[j],t);
       b2[i]+=u;b2[j]-=u;any|=u!=0;
     };
     if(i%w)edge(i-1);
     if(i>=w)edge(i-w);
  }
  if(!any)return;
  transform(b2,w,h,false);
  const auto X=lift::eigen(w);const auto Y=lift::eigen(h);
  const auto qbuf=tu.getCoeffs(id);
  auto scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(w)][gp_sizeIdxInfo->idxFrom(h)];
  int state=0;
  for(int j=n-1;j>=0;--j){
    int p=scan[j].idx,x=p%w,y=p/w;
    int m=std::abs(qbuf.at(x,y));
    if(p&&!m&&(reach>>cls(p,w)&1)){
      int64_t denom=int64_t(X[x]+Y[y])+(state&1?96:24)*Q;
      int z=divide(int64_t(b2[p])*Q,128*denom);
      buf.at(x,y)=std::clamp(z,-32768,32767);
    }
    state=((state&1)<<1)^((state>>1)^(m&1));
  }
}
} // namespace tq2z
