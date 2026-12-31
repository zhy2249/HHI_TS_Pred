#pragma once
#include "wide.h"

#include <set>
#include "EncoderLib/CABACWriter.h"
#include "EncoderLib/BinEncoder.h"
namespace fold {
struct Measure{
 BitEstimator_Std bins;
 CABACWriter writer{bins,nullptr};
 int width,height,skip,last=-1;
 FILE *fp,*out;
 std::vector<unsigned char> raw;
 TransBuffer buf;
 Measure(){
  fp=fopen(getenv("TQ_RAW"),"rb");out=fopen("costs.csv","wb");
  width=atoi(getenv("TQ_W"));height=atoi(getenv("TQ_H"));skip=atoi(getenv("TQ_START"));
  if(!fp||!out||width<1||height<1)abort();
  raw.resize(width*height);
  fprintf(out,"id,poc,x,y,w,h,qp,intra,type,K,L,j,near,state,q,src,y,step,du\n");
 }
 void frame(int poc){
    if(poc==last)return;
    if(fseek(fp,1L*(poc+skip)*width*height*3/2,SEEK_SET)||fread(raw.data(),1,raw.size(),fp)!=raw.size())abort();
    last=poc;
 }
};
inline void test(TrQuant&tr,TransformUnit&tu,const CPelBuf&pred,const CPelBuf&decoded,
 const QpParam&qp,const std::vector<Pel>&lut,bool orgCurve,bool predCurve,int intra){
 const CompID c=COMP_Y;const auto& s=*tu.cs->slice;const auto &b=tu.blocks[c];
 const int w=b.width,h=b.height,n=w*h,L=tu.lastPos[c];
 if(!eligible(tu)||L<0||tu.mtsIdx[c]==MtsType::SKIP||
     !TU::getDelayedSignCoding(tu,c))return;
 auto it=entries.find(id(tu));if(it==entries.end())abort();
 static Measure a;static int ordinal=0;ordinal++;
 a.frame(s.m_poc);
 const Ctx&ctx=it->second;Pel org[1024],work[1024];int target[1024],pre[1024];
 for(int y=0,i=0;y<h;y++)for(int x=0;x<w;x++,i++){
    int v=4*a.raw[(b.y+y)*a.width+b.x+x];int p=pred.at(x,y);
    target[i]=orgCurve?lut[v]:v;pre[i]=predCurve?lut[std::clamp(p,0,1023)]:p;
    org[i]=target[i]-pre[i];
 }
 TransList list;list.push_back(tu.mtsIdx[c]);tr.preCalcTrans(tu,c,CPelBuf(org,b),list,a.buf,false);
 auto *src=a.buf[tu.mtsIdx[c]];
 auto *q=tu.getCoeffs(c).buf;std::vector<TCoeff> base(q,q+n);
 unsigned old=tu.numPredAreaSigns[c];int nn=old&65535;
 auto flags=tu.getSignsPredArea(c);std::vector<uint8_t> prev(flags,flags+nn);
 auto restore=[&](){
    std::copy(base.begin(),base.end(),q);tu.lastPos[c]=L;tu.numPredAreaSigns[c]=old;
    std::copy(prev.begin(),prev.end(),flags);
 };
 double lambda=realPrice(tu);
 auto*scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(w)][gp_sizeIdxInfo->idxFrom(h)];
 int nos=0,s0=0;
 for(int j=0;j<n;j++)if(base[scan[j].idx]){nos++;s0^=(abs(base[scan[j].idx])&1)<<(j&1);}
 gr.init(tu,qp);
 TCoeff iy[1024]={};CoeffBuf y(iy,b);tr.getQuant()->dequant(tu,y,c,qp);
 int st=0;
 auto ds=[&](int j){return scan[j].idx;};
 int q0=qp.Qp(false)+1;int norm=TU::needsSqrt2Scale(tu,c);int sh=getTransformShift(10,b.size(),15);
 double step=std::ldexp(g_invQuantScales[norm][q0%6],q0/6+sh-norm-7),du=std::ldexp(1.,norm-2*sh)/lambda;
 for(int j=L;j>=0;--j){
   int k=ds(j);int l=std::abs(q[k]);
   if(l){
     int num=0;for(int h=-3;h<=3;h++)if(j+h>=0&&j+h<=L&&h!=0&&q[ds(j+h)])num++;
     fprintf(a.out,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.12f,%.12f\n",
       ordinal,s.m_poc,b.x,b.y,w,h,qp.Qp(false),intra,int(tu.mtsIdx[c]),nos,L,j,num,st,int(q[k]),int(src[k]),int(iy[k]),step,du);
   }
   st=((st&1)<<1)^((st>>1)^(l&1));
 }
 (void)lambda;(void)work;(void)ctx;(void)restore;(void)s0;
 entries.erase(it);
}
}
