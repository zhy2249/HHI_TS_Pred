#pragma once
#include "CommonLib/TrQuant.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include <algorithm>
#include <cmath>
#include <cstdint>
namespace tilt {
struct Scale{
 int u=0,s=0;
 double factor=0;
 void init(const TransformUnit&tu,const QpParam&qp,double lam){
   const auto& b=tu.blocks[COMP_Y];const int Q=qp.Qp(false)+1;
   const int t=getTransformShift(10,b.size(),15),m=TU::needsSqrt2Scale(tu,COMP_Y);
   u=g_invQuantScales[m][Q%6];s=7+m-t-Q/6;factor=std::ldexp(1.,SCALE_BITS+m-2*t)/lam;
 }
 int gap(int k)const{return s>0?(k*u+(1<<(s-1)))>>s:k*u*(1<<(-s));}
 int center(int k)const{int d=k<64?63/k:0;return std::min(32767,((1024-d)*gap(k)+d*gap(k+1))>>10);}
 int priceStep(int n)const{return (n*gap(1)+8)>>4;}
 static int delta(int r,int k,bool first){
    if(r<1)return 0;
    if(r<4)return 1<<(r-1);
    if(r==4)return -1;
    if(r==5)return first?3:1;
    if(r==6)return first?4:k==2?2:1;
    if(r==7)return first?6:k==2?4:2;
    if(r==8)return first?2:0;
    if(r==9)return first?1:-1;
    return 0;
 }
 int shift(int mode,int k,bool first)const{
   int m=delta(mode,k,first);
   return m<0?-priceStep(-m):priceStep(m);
 }
 int cost(int a,int k,int m,bool first)const{
    int c=center(k),b=c-shift(m,k,first);
    return b*(b-2*a);
 }
 void synth(const TransformUnit&tu,TCoeff*y,int mode)const{
   if(mode<1)return;
   const auto &b=tu.blocks[COMP_Y];const int w=b.width,h=b.height;
   auto*scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(w)][gp_sizeIdxInfo->idxFrom(h)];
   if(mode>=10){
      const int L=tu.lastPos[COMP_Y];int j0=scan[L].idx;const int lead=std::abs(y[j0]);
      int64_t norm=0;int n=0;
      for(int j=0;j<w*h;j++)if(y[j]){norm+=int64_t(y[j])*y[j];n++;}
      if(n==0)abort();
      const int g=gap(1),d=priceStep(2);
      const int center0=std::max(lead-d,1);
      int64_t dif=int64_t(lead)*lead-int64_t(center0)*center0;
      for(int j=0;j<w*h;j++)if(y[j]){
        int x=std::abs(y[j]);int mult=1;
        if(mode==10){
          const int64_t carry=(int64_t(d)*lead*x+norm/2)/norm;
          x=x-(j==j0?d:0)+int(carry);
        }else if(mode==11){
          x=x-(j==j0?d:0)+(d+n/2)/n;
        }else if(mode==12){
          x=(j==j0?x-d:x+priceStep(1));
        }else if(mode==13){
          x=int(std::lround((j==j0?center0:x)*sqrt(double(norm)/std::max(1.,double(norm-dif)))));
        }else if(mode==14){
          const int64_t carry=(int64_t(d)*lead*x+norm/2)/norm;
          x=x-(j==j0?d:0)+int(carry)+(j==j0?0:(g+16)/32);
        }
        (void)mult;
        y[j]=(y[j]<0?-1:1)*std::clamp(x,1,32767);
      }
      return;
   }
   int st=0,L=tu.lastPos[COMP_Y];auto q=tu.getCoeffs(COMP_Y);
   for(int j=L;j>=0;j--){
      const int pos=scan[j].idx,m=std::abs(q.at(pos%w,pos/w));
      if(m){
         int k=2*m-(st&1);
         int d=shift(mode,k,j==L);
         if(std::abs(y[pos])!=center(k)&&std::abs(y[pos])<32767)abort();
         y[pos]=std::clamp(y[pos]+(y[pos]<0?d:-d),-32768,32767);
      }
      st=((st&1)<<1)^((st>>1)^(m&1));
   }
 }
};
inline thread_local int route=-1;
inline thread_local Scale sc;
}
