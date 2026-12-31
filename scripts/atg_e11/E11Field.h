#pragma once
#include "UnitTools.h"
#include "CodingStructure.h"
#include "Quant.h"
#include "E11Params.h"
#include <algorithm>
#include <cstdint>
namespace e11 {
inline int divNearest(int64_t x,int64_t y){return int(x<0?-((-x+y/2)/y):(x+y/2)/y);}
inline void refine(const TransformUnit&tu,CompID c,CoeffBuf buf,const QpParam&qp,unsigned method){
 if(!method||c!=COMP_Y||tu.mtsIdx[c]!=MtsType::DCT2_DCT2||tu.cs->slice->m_depQuantEnabledIdc!=1||
    !TU::getCbf(tu,c)||tu.lastPos[c]<0||TU::getNstIdx(tu,c))return;
 const auto &b=tu.blocks[c];const int w=b.width,h=b.height;
 if(w<4||h<4||w>32||h>32)return;
 const auto &sps=*tu.cs->sps;
 if(sps.m_bitDepths[ChannelType::LUMA]!=10||sps.m_spsRangeExtension.m_extendedPrecisionProcessingFlag)return;
 const int q=qp.Qp(false)+1,rt=TU::needsSqrt2Scale(tu,c);
 const int range=sps.getMaxLog2TrDynamicRange(ChannelType::LUMA);
 const int shift=7-q/6-getTransformShift(10,b.size(),range)+rt;
 if(shift>12||shift< -8||range>17||q<0)return;
 const int unit=(g_invQuantScales[rt][q%6]<<12)>>std::max(shift,0);
 const int64_t step=int64_t(unit)<<std::max(-shift,0);
 if(step<=0||step>(int64_t(1)<<28))return;
 // Freeze the observed coefficients. The new residuals never feed the observation setters.
 const int area=w*h;int8_t norm[1024];int nnz=0,den=8;
 for(int y=0,j=0;y<h;y++)for(int x=0;x<w;x++,j++){
    int origin=buf.at(x,y);
    int a=0;
    if(origin){
      ++nnz;
      const int64_t t=int64_t(8192)*std::abs(origin);
      a=(origin<0?-1:1)*(1+int(t>=3*step)+int(t>=5*step));
      den+=a*a;
    }
    norm[j]=int8_t(a);
 }
 if(nnz==0)return;
 const int density=8*nnz<area?0:3*nnz<area?1:2;
 const int group=2*density+int(CU::isIntra(*tu.cu));
 constexpr int dx[]={1,0,1,1,2,0},dy[]={0,1,1,-1,0,2};
 auto value=[&](int x,int y)->int{return unsigned(x)<unsigned(w)&&unsigned(y)<unsigned(h)?int(norm[y*w+x]):0;};
 int corr[6]={};
 if(method&4u){
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
       int a=value(x,y);if(!a)continue;
       for(int j=0;j<6;j++)corr[j]+=a*value(x+dx[j],y+dy[j]);
    }
 }
 int gain[4][6];
 for(int s=0;s<4;s++)for(int j=0;j<6;j++){
    const auto &a=beta[group][s];
    gain[s][j]=a[j]+divNearest(a[6+j]*int64_t(corr[j]),den);
 }
 const int lo=-(1<<range),hi=-lo-1;
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
    int orig=value(x,y),s=std::abs(orig);
    if(!(method&(s?2u:1u)))continue;
    int direction=(orig>0)-(orig<0);
    int delta=direction*beta[group][s][12],balance=0;
    for(int j=0;j<6;j++){
       const int a=value(x-dx[j],y-dy[j]),b0=value(x+dx[j],y+dy[j]);
       if(j!=3)balance+=int(a!=0)-int(b0!=0);
       delta+=(a+b0)*gain[s][j];
    }
    delta+=direction*balance*beta[group][s][13];
    delta=std::clamp(delta,-128,128);
    buf.at(x,y)=std::clamp(buf.at(x,y)+divNearest(delta*step,1<<20),lo,hi);
 }
}
}
