#pragma once
#include "collect.h"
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
  fprintf(out,"id,poc,x,y,w,h,qp,intra,K,ls,method,sy,choice,last,nz,d0,d1,bits,lambda,cut,hits,changed\n");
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
 if(!eligible(tu)||L<0||tu.mtsIdx[c]!=MtsType::DCT2_DCT2||TU::getNstIdx(tu,c)||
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
 double lambda=.57*exp2((qp.Qp(false)-12.)/3.);
 auto*scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(w)][gp_sizeIdxInfo->idxFrom(h)];
 int nos=0,s0=0;
 for(int j=0;j<n;j++)if(base[scan[j].idx]){nos++;s0^=(abs(base[scan[j].idx])&1)<<(j&1);}
 int hcnt=0,units=0,entry=0,state0=0;
 for(int j=L;j>=0;j--){
    int u=abs(q[scan[j].idx]);
    if(u==1){units++;hcnt+=state0&1;entry+=(j==L);}
    state0=((state0&1)<<1)^((state0>>1)^(u&1));
 }
 std::set<std::vector<TCoeff>> seen;
 auto measure=[&](int sy,int choice){
   int pop=0,sycheck=0,last=-1;
   for(int j=0;j<n;j++)if(q[scan[j].idx]){
      last=j;pop++;sycheck^=(abs(q[scan[j].idx])&1)<<(j&1);
   }
   if(sy!=sycheck||last!=tu.lastPos[c]||last<0)abort();
   bool use=tr.prdCoeffSigns(tu,c,predCurve?&lut:nullptr);
   if(choice==0&&mode==0&&(old!=tu.numPredAreaSigns[c]||!std::equal(prev.begin(),prev.end(),flags)))abort();
   auto &writer=a.writer;writer.getCtx()=ctx;writer.resetBits();CUCtx cuCtx;
   cuCtx.isDQPCoded=true;cuCtx.isChromaQpAdjCoded=true;
   writer.residual_coding_last(tu,c,&cuCtx);
   writer.residual_coding_coef(tu,c,&cuCtx);
   writer.residual_coding_sign(tu,c);
   double bits=double(writer.getEstFracBits())/(1<<SCALE_BITS);
   PelBuf rec(work,b);tr.invTransformNxN(tu,c,rec,qp,false);
   int64_t dist[2]={0,0};int delta=0;
   for(int m=0;m<2;m++){
      if(m){d1=true;tr.invTransformNxN(tu,c,rec,qp,false);d1=false;}
      for(int j=0;j<n;j++){
        if(!m&&!choice&&work[j]!=decoded.at(j%w,j/w))abort();
        int e=target[j]-std::clamp(pre[j]+int(work[j]),0,1023);
        dist[m]+=e*e;
      }
   }
   for(int j=0;j<n;j++)delta+=q[j]!=base[j];
   int unique=int(seen.insert(std::vector<TCoeff>(q,q+n)).second);
   fprintf(a.out,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%lld,%lld,%.10f,%.12f,%d,%d,%d\\n",
     ordinal,s.m_poc,b.x,b.y,w,h,qp.Qp(false),intra,nos,L,mode,sy,choice,last,pop,(long long)dist[0],(long long)dist[1],bits,lambda,step,unique,delta);
   (void)use;
 };
 mode=0;price(tu,qp,lambda,hcnt,units,entry);restore();measure(s0,0);
 for(mode=0;mode<=5;++mode){
    restore();price(tu,qp,lambda,hcnt,units,entry);solve(tu,CCoeffBuf(src,b),qp,lambda,ctx);
    for(int t=0;t<4;t++){
      auto&l=leaf[t];if(l.last<0)continue;
      restore();std::copy_n(l.q,n,q);tu.lastPos[c]=l.last;measure(t,1);
    }
 }
 mode=0;d1=false;restore();entries.erase(it);
}
}
