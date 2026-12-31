#pragma once
#include "DQTrace.h"
namespace twins {
inline FILE* report(){static FILE* f=fopen("twins.csv","w");return f;}
inline thread_local int mode=0;
inline thread_local int hits[2]={};
inline void move(const TransformUnit&tu,CoeffBuf buff,const QpParam&qp){
 const auto &b=tu.blocks[COMP_Y];auto lab=tu.getCoeffs(COMP_Y);
 const int W=b.width,H=b.height,L=tu.lastPos[COMP_Y];hits[0]=hits[1]=0;
 if(L<2)return;
 const int Q=qp.Qp(false)+1,m=TU::needsSqrt2Scale(tu,COMP_Y);
 const int sh=7+m-getTransformShift(10,b.size(),15)-Q/6;
 const int scale=g_invQuantScales[m][Q%6];
 auto center=[&](int k){
    auto g=[&](int a){int64_t t=int64_t(a)*scale;return sh>0?(t+(1LL<<(sh-1)))>>sh:t*(1LL<<(-sh));};
    int v=k<64?63/k:0;
    return int(std::min<int64_t>(32767,((1024-v)*g(k)+v*g(k+1))>>10));
 };
 auto*scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(W)][gp_sizeIdxInfo->idxFrom(H)];
 auto value=[&](int j){return int(std::abs(lab.buf[scan[j].idx]));};
 for(int j=L,state=0;j>=0;j--){
    int v=value(j);
    if(j>0&&j<L&&v>0){
       int a=state&1;
       bool closed=(value(j+1)+value(j-1)==1);
       if(closed)++hits[a];
       if((closed||mode==4)&&(!a||mode==1||mode==3||mode==5)){
         auto &y=buff.buf[scan[j].idx];
         int t=center(2*v-a),u=center(2*v-(1-a));
         ret::require(std::abs(y)==t||std::abs(y)>=32767,54);
         int d=mode==3||mode==5?16:8;
         int h=(std::abs(u-t)+d/2)/d*(u<t?-1:1);
         if(mode==5)h=-h;
         y=(y>=0?1:-1)*std::clamp(t+h,1,32767);
       }
    }
    state=((state&1)<<1)^((state>>1)^(v&1));
 }
}
}
