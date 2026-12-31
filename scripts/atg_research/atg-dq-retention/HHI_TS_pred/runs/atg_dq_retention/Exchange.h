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
    // Triple read as high, middle, low. All three sites are disjoint across triples.
    if(j>0&&j<L&&j%3==1&&value(j+1)+value(j-1)==1){
       const bool high=value(j+1)!=0;
       // If the companion would be a DC-only MTS/NST, omit that pair.
       if(!(j==1&&j+1==L&&v==0&&tu.mtsIdx[COMP_Y]!=MtsType::DCT2_DCT2)){
          const int a=state>>1,mid=state&1;
          const int i=high?j+1:j-1,l=high?j-1:j+1;
          auto &src=buff.buf[scan[i].idx];auto &dst=buff.buf[scan[l].idx];
          const int s0=src>=0?1:-1;
          int left=center(2-a),right=center(2-(a^(v&1)));
          int old=high?left:right,bed=high?right:left;
          ret::require(std::abs(src)==old&&dst==0,57);
          ++hits[high?0:1];
          if(mode!=5)dst=(mode==2||mode==4?-1:1)*s0*((bed+8)/16);
          if(mode==1||mode==2||mode==5){
             src=s0*std::max(1,old-(old+8)/16);
             if(v){
                auto &y=buff.buf[scan[j].idx];const int x0=center(2*v-mid),x1=center(2*v-1+mid);
                int h=(std::abs(x1-x0)+8)/16*(x1<x0?-1:1);
                ret::require(std::abs(y)==x0||std::abs(y)>=32767,58);
                y=(y>=0?1:-1)*std::clamp(x0+h,1,32767);
             }
          }
       }
    }
    state=((state&1)<<1)^((state>>1)^(v&1));
 }
}
}
