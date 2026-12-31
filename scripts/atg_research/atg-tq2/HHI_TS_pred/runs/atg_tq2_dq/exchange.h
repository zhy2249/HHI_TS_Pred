#pragma once
#include <algorithm>
#include <cstdint>
#include <array>
#include <stdexcept>
#include "weights.h"
namespace shift {
inline thread_local int option=0;
inline int64_t down(int64_t x,int64_t y){return x>=0?x/y:-((-x+y-1)/y);}
inline int64_t nearest(int64_t v,int64_t m){return v>=0?(v+m/2)/m:-((-v+m/2)/m);}
struct Work{int slot,scan,h,e,base,sign;int64_t delta,rem;};
inline void apply(const TransformUnit&tu,CompID id,CoeffBuf data,const QpParam &qp,int mode){
 if(!mode||id!=COMP_Y||tu.mtsIdx[id]!=MtsType::DCT2_DCT2||tu.cs->slice->m_depQuantEnabledIdc!=1||
    tu.cs->slice->m_explicitScalingListUsed||TU::getNstIdx(tu,id)||tu.lastPos[id]<0)return;
 const auto& a=tu.blocks[id];int w=a.width,h=a.height;
 if(w<4||h<4||w>32||h>32||tu.cs->sps->m_bitDepths[ChannelType::LUMA]!=10||
   tu.cs->sps->getMaxLog2TrDynamicRange(ChannelType::LUMA)!=15)return;
 int q=qp.Qp(false)+1,norm=TU::needsSqrt2Scale(tu,id);
 int shift=7-q/6-getTransformShift(10,a.size(),15)+norm;
 if(q<0||shift>12||shift<-8)return;
 int scale=g_invQuantScales[norm][q%6];
 auto level=[&](int x){return shift>0?(scale*x+(1<<(shift-1)))>>shift:scale*x*(1<<(-shift));};
 auto value=[&](int x){int k=63/x;return ((1024-k)*level(x)+k*level(x+1))>>10;};
 int d=value(2)-value(1);
 if(d<2||value(2)+d>32767)return;
 auto *scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(w)][gp_sizeIdxInfo->idxFrom(h)];
 auto* qbuf=tu.getCoeffs(id).buf;
 Work x[1024];int n=0,u=0,e=0,s=0;
 for(int j=tu.lastPos[id];j>=0;j--){
   int p=scan[j].idx;int m=qbuf[p];
   if(abs(m)==1){
     int f=j==tu.lastPos[id];
     auto v=data.at(p%w,p/w);
     if(abs(v)!=value(2-(s&1)))throw std::runtime_error("dequantization phase");
     x[n++]={p,j,s&1,f,abs(v),(v<0?-1:1),0,0};u+=(s&1);e+=f;
   }
   s=((s&1)<<1)^((s>>1)^(abs(m)&1));
 }
 if(n==0)return;
 const int *c=co[mode];
 int64_t target=nearest(int64_t(d)*(n*c[0]+u*c[1]+e*c[2]),128);
 int64_t count=0,den=128*n;
 for(int j=0;j<n;j++){
   auto &b=x[j];
   int64_t v=int64_t(d)*(n*(c[0]+b.h*c[1]+b.e*c[2])+(n*b.h-u)*c[3]+(n*b.e-e)*c[4]);
   b.delta=down(v,den);b.rem=v-b.delta*den;count+=b.delta;
 }
 int bump=int(target-count);
 if(bump<0||bump>n)throw std::runtime_error("sum");
 // Equal remainders are resolved in reverse scan order. Only three kinds occur.
 for(int j=0;j<n;j++){
    int before=0;
    for(int k=0;k<n;k++)
      before+=x[k].rem>x[j].rem||(x[k].rem==x[j].rem&&k<j);
    x[j].delta+=before<bump;
 }
 int64_t got=0;
 for(int j=0;j<n;j++){
    auto &b=x[j];int v=b.base+int(b.delta);if(v<=0||v>32767)throw std::runtime_error("range");
    data.at(b.slot%w,b.slot/w)=b.sign*v;got+=b.delta;
 }
 if(got!=target)throw std::runtime_error("total");
}
}
