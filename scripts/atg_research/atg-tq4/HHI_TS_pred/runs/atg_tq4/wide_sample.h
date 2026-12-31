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
  fprintf(out,"id,poc,x,y,w,h,qp,intra,K,ls,sy,mode,last,nz,bits,lambda,D,sum,energy,type,bidx,tra,dc,n0\n");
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
 auto measure=[&](int sy,int choice){
   int pop=0,sycheck=0,last=-1;
   for(int j=0;j<n;j++)if(q[scan[j].idx]){
      last=j;pop++;sycheck^=(abs(q[scan[j].idx])&1)<<(j&1);
   }
   if((tu.mtsIdx[c]==MtsType::DCT2_DCT2 && sy!=sycheck)||last!=tu.lastPos[c]||last<0)abort();
   bool use=tr.prdCoeffSigns(tu,c,predCurve?&lut:nullptr);
   if(choice==-1&&(old!=tu.numPredAreaSigns[c]||!std::equal(prev.begin(),prev.end(),flags)))abort();
   auto &writer=a.writer;writer.getCtx()=ctx;writer.resetBits();CUCtx cuCtx;
   cuCtx.isDQPCoded=true;cuCtx.isChromaQpAdjCoded=true;
   writer.residual_coding_last(tu,c,&cuCtx);
   writer.residual_coding_coef(tu,c,&cuCtx);
   writer.residual_coding_sign(tu,c);
   const MtsType tt=tu.mtsIdx[c];
   if(isMTS(tt)){
     if(!cuCtx.mtsLastScanPos||cuCtx.violatesMtsCoeffConstraint)return;
     int cls=(cuCtx.mtsCoeffAbsSum>32)?2:(cuCtx.mtsCoeffAbsSum>6);
     if(CU::isIntra(*tu.cu) && int(tt)-int(MtsType::MTS_1)>=int(MTS_NCANDS[cls]))return;
   }
   if(isNST(tt)&&(!cuCtx.lfnstLastScanPos||cuCtx.violatesLfnstConstrained[ChannelType::LUMA]))return;
   writer.nst_idx(tu,cuCtx);writer.mts_idx(tu,cuCtx);
   double bits=double(writer.getEstFracBits())/(1<<SCALE_BITS);
   PelBuf rec(work,b);
   act=true;tran=choice;
   tr.invTransformNxN(tu,c,rec,qp,false);
   act=false;
   int64_t d=0;int sum=0,energy=0;
   for(int j=0;j<n;j++){
     if(choice==-1 && work[j]!=decoded.at(j%w,j/w))abort();
     int e=target[j]-std::clamp(pre[j]+int(work[j]),0,1023);
     d+=e*e;sum+=std::abs(q[j]);energy+=int(q[j]*q[j]);
   }
   fprintf(a.out,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.12f,%.17g,%lld,%d,%d,%d,%d,%d,%d,%d\n",
     ordinal,s.m_poc,b.x,b.y,w,h,qp.Qp(false),intra,nos,L,sy,choice,last,pop,bits,lambda,(long long)d,sum,energy,int(tu.mtsIdx[c]),int(CU::isIBC(*tu.cu)),int(TU::getNstIdx(tu,c)),int(q[0]),int(base[0]));
   (void)use;
 };
 restore();measure(s0,-1);
 for(int m=0;m<grid4::MODES;m++){
    TCoeff dual[1024];
    double norm=grid4::analysis(src,dual,m,gr);
    restore();solve(tu,CCoeffBuf(dual,b),qp,lambda/norm,ctx);
    for(int t=0;t<4;t++){
      auto&l=leaf[t];if(l.last<0)continue;
      restore();std::copy_n(l.q,n,q);tu.lastPos[c]=l.last;measure(t,m);
    }
    restore();measure(s0,m);
 }
 restore();entries.erase(it);
}
}
