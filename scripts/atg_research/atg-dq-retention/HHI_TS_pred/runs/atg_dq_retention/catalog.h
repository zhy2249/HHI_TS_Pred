#pragma once
#include "CommonLib/TrQuant.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Contexts.h"
#include "CommonLib/ContextModelling.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <algorithm>
#include <cmath>
namespace probe {
struct Input {
  int w,h,start,frame=-1;
  FILE *src=nullptr;
  std::vector<unsigned char> raw;
  TransBuffer t;
  Input(){
    src=fopen(getenv("TQ_RAW"),"rb");w=atoi(getenv("TQ_W"));h=atoi(getenv("TQ_H"));start=atoi(getenv("TQ_START"));
    if(!src||!w||!h)abort();
    raw.resize(w*h);
  }
  void seek(int p){
    if(frame==p)return;
    if(fseek(src,1L*(p+start)*w*h*3/2,SEEK_SET)||fread(raw.data(),1,raw.size(),src)!=raw.size())abort();
    frame=p;
  }
};
inline bool eligible(const TransformUnit&tu){
 const auto &b=tu.blocks[COMP_Y];const auto&s=*tu.cs->slice;
 return b.width>=4&&b.height>=4&&b.width<=32&&b.height<=32&&s.m_depQuantEnabledIdc==1&&
  !s.m_explicitScalingListUsed&&!s.m_signDataHidingEnabledFlag&&s.m_sps->m_bitDepths[ChannelType::LUMA]==10;
}
inline void sample(TrQuant&tr,TransformUnit&tu,const CPelBuf&pred,const CPelBuf&decoded,
  const QpParam&qp,const std::vector<Pel>&lut,bool orgCurve,bool predCurve,int intra){
 const CompID c=COMP_Y;const auto &s=*tu.cs->slice;const auto&b=tu.blocks[c];
 const int w=b.width,h=b.height,n=w*h,L=tu.lastPos[c];
 if(!eligible(tu)||L<0||tu.mtsIdx[c]==MtsType::SKIP||!TU::getDelayedSignCoding(tu,c))return;
 static Input a;static FILE* out=fopen("region.bin","wb");
 a.seek(s.m_poc);
 Pel org[1024];int32_t y[1024][7]{};TCoeff orig[1024]{};
 for(int j=0,i=0;j<h;j++)for(int k=0;k<w;k++,i++){
    int v=4*a.raw[(b.y+j)*a.w+b.x+k];int p=pred.at(k,j);
    y[i][0]=orgCurve?lut[v]:v;y[i][1]=predCurve?lut[std::clamp(p,0,1023)]:p;
    y[i][2]=decoded.at(k,j);org[i]=y[i][0]-y[i][1];
 }
 CoeffBuf reco(orig,b);tr.getQuant()->dequant(tu,reco,c,qp);
 TransList list;list.push_back(tu.mtsIdx[c]);tr.preCalcTrans(tu,c,CPelBuf(org,b),list,a.t,false);
 auto *src=a.t[tu.mtsIdx[c]];
 auto q=tu.getCoeffs(c);
 auto*scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(w)][gp_sizeIdxInfo->idxFrom(h)];
 int nz=0;for(int i=0;i<n;i++){
     y[i][3]=q.at(i%w,i/w);y[i][4]=orig[i];y[i][5]=src[i];y[i][6]=scan[i].idx;
     nz+=y[i][3]!=0;
 }
 int32_t z[]={s.m_poc,b.x,b.y,w,h,qp.Qp(false),L,nz,intra,orgCurve,predCurve,int(tu.cu->sbtInfo),int(CU::isIBC(*tu.cu)),int(tu.cu->mergeFlag),int(tu.cu->affine),int(tu.mtsIdx[c])};
 if(!out||fwrite(z,sizeof(z),1,out)!=1||fwrite(y,sizeof(y[0]),n,out)!=size_t(n))abort();
}
}
