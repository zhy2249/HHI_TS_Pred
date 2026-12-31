#pragma once
#include "collect.h"
#include "synthesis.h"
namespace shift{
inline thread_local int option=0;
inline void apply(const TransformUnit&tu,CompID id,CoeffBuf buf,const QpParam&qp,int mode){
 const auto&b=tu.blocks[id];int w=b.width,h=b.height;
 if(id!=COMP_Y||!mode||w<4||h<4||w>32||h>32||!fold::eligible(tu))return;
 int q=qp.Qp(false)+1,alt=TU::needsSqrt2Scale(tu,id),shift=7-q/6-getTransformShift(10,b.size(),15)+alt;
 if(shift>12||shift< -8||q<0)return;
 int s=g_invQuantScales[alt][q%6];
 lift::Map op;op.w=w;op.h=h;
 op.t=lift::divide(107019LL*s*(1<<std::max(0,-shift)),1024LL<<std::max(0,shift));
 int pos[1024];auto scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(w)][gp_sizeIdxInfo->idxFrom(h)];
 auto qbuf=tu.getCoeffs(id);
 for(int i=0;i<w*h;i++){
   pos[i]=scan[i].idx;op.label[i]=qbuf.at(i%w,i/w);op.input[i]=buf.at(i%w,i/w);
 }
 op.geometry(pos);lift::Plane z{};
 op.synth(mode,z);
 for(int i=0;i<w*h;i++)buf.at(i%w,i/w)=z[i];
}
}
