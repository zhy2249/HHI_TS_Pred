#pragma once
#include <algorithm>
#include <cstdint>
#include "CommonLib/UnitTools.h"
#include "CommonLib/TrQuant.h"
#include "CommonLib/CodingStructure.h"

// TQ2-D1. Apply only after coefficient signs have been recovered.
// The original levels and the state path used to code them stay intact.
namespace tq2d {
inline int64_t floorRatio(int64_t v, int64_t q) { return v < 0 ? -((-v+q-1)/q) : v/q; }

struct Allocation {
  int count[3]{}, lower[3]{}, prior[3]{}, done[3]{};
  int64_t rem[3]{};
  void prepare(int gap) {
    // Classes 0, 1 and 2 correspond to the two DQ phases and the entry level.
    const int n = count[0]+count[1]+count[2];
    const int score[3]={0,5,-13};
    const int sum=5*count[1]-13*count[2];
    const int den=128*n;
    int left=-int((int64_t(7)*gap*n+64)/128);
    for(int i=0;i<3;i++){
      int64_t a=int64_t(gap)*(n*(score[i]-7)-sum);
      lower[i]=int(floorRatio(a,den));
      rem[i]=a-int64_t(lower[i])*den;
      left-=count[i]*lower[i];
    }
    CHECK(left<0 || left>n, "TQ2-D1 allocation");
    for(int i=0;i<3;i++){
      prior[i]=left;
      for(int k=0;k<3;k++)if(rem[k]>rem[i])prior[i]-=count[k];
    }
  }
  int take(int i) {
    int rank=0;
    for(int j=0;j<3;j++)if(rem[j]==rem[i])rank+=done[j];
    ++done[i];
    return lower[i]+int(rank<prior[i]);
  }
};

inline void reconstruct(const TransformUnit &tu, CompID id, CoeffBuf buf, const QpParam &qp) {
  const auto &sps=*tu.cs->sps;
  if(id!=COMP_Y||(!sps.m_tq2D1 && !fold::d1)||tu.mtsIdx[id]!=MtsType::DCT2_DCT2||
     tu.lastPos[id]<0||tu.cs->slice->m_depQuantEnabledIdc!=1||
     tu.cs->slice->m_explicitScalingListUsed||TU::getNstIdx(tu,id)||
     sps.m_bitDepths[ChannelType::LUMA]!=10||
     sps.getMaxLog2TrDynamicRange(ChannelType::LUMA)!=15)return;
  const auto &b=tu.blocks[id];
  const int w=b.width,h=b.height;
  if(w<4||w>32||h<4||h>32)return;
  int q=qp.Qp(false)+1;
  if(q<0)return;
  int norm=TU::needsSqrt2Scale(tu,id),shift=7-q/6-getTransformShift(10,b.size(),15)+norm;
  if(shift>12||shift< -8)return;
  int scale=g_invQuantScales[norm][q%6];
  auto level=[&](int a){return shift>0?(scale*a+(1<<(shift-1)))>>shift:scale*a*(1<<(-shift));};
  auto center=[&](int a){int k=63/a;return ((1024-k)*level(a)+k*level(a+1))>>10;};
  int m1=center(1),m2=center(2),gap=m2-m1;
  if(gap<2||m2+gap>32767)return;
  auto scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(w)][gp_sizeIdxInfo->idxFrom(h)];
  const auto qbuf=tu.getCoeffs(id);
  Allocation a;
  const int last=tu.lastPos[id];
  // Two scans, constant storage. The sign of a synthesized value is unchanged.
  for(int pass=0;pass<2;pass++){
    int s=0;
    for(int j=last;j>=0;--j){
      int p=scan[j].idx,x=p%w,y=p/w;
      int m=std::abs(qbuf.at(x,y));
      if(m==1){
        int group=j==last?2:(s&1);
        if(pass==0)++a.count[group];
        else{
          TCoeff &v=buf.at(x,y);
          CHECK(std::abs(v)!=((s&1)?m1:m2), "TQ2-D1 unexpected dequantized level");
          int delta=a.take(group);
          v+=v<0?-delta:delta;
        }
      }
      s=((s&1)<<1)^((s>>1)^(m&1));
    }
    if(!pass){
      if(!a.count[0]&&!a.count[1]&&!a.count[2])return;
      a.prepare(gap);
    }
  }
}
} // namespace tq2d
