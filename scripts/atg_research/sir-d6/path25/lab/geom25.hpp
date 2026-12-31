#pragma once
#include "events25.hpp"
namespace geo25{
using namespace span25;
constexpr int M=160;
constexpr double lnstep=M_LN2/16.;
struct Fold{
 alignas(64)float c[M]{};
 int pos=0;
 void build(Full&b,const Event&e,const Side&s){
  const auto&t=s.val;int k=t[12];
  int16_t x[16],h[16],n[16],v[16],p[16],r[16];int32_t q[8];
  memcpy(x,&b.xx,32);memcpy(h,b.state.h,32);memcpy(n,&b.same,32);memcpy(p,&b.projected,32);
  auto read=_mm256_sll_epi16(bank23::decoded(b.slot().read),_mm_cvtsi32_si128((b.token>>9)&7));
  _mm256_storeu_si256((__m256i*)v,read);memcpy(q,&b.ss,32);
  auto w=b.net.head.peak(e.u>>4);_mm256_storeu_si256((__m256i*)r,w);
  if(!b.hist.ongoing){
   pos=k;
   c[8]=k;c[9]=prior[e.u]/2;c[10]=(int(e.u)-256)/128.f;
   c[11]=s.layer/3.f;c[12]=int(e.extra.quality>>5);c[13]=(int(e.extra.quality&31)-12)/8.f;
   c[14]=t[7]&1;c[15]=int(t[6])-8;
   for(int j=0;j<16;j++){
    c[16+j]=(int(h[j])+n[j])/512.f;
    c[32+j]=x[j]/512.f;
    c[48+j]=h[j]/512.f;
    c[64+j]=p[j]/32.f;
   }
  }
  c[0]=1;c[1]=(int(e.u)-256)/128.f;c[2]=prior[e.u]/2;
  c[3]=b.amount/32.f;c[4]=b.secondary/32.f;
  c[5]=b.filter.shift/4.f;c[6]=b.edge.read(b.t,b.map)/4.f;c[7]=c[1]*c[3];
  for(int j=0;j<16;j++){
   c[80+j]=c[16+j]*c[1];
   c[96+j]=c[16+j]*c[3];
   c[112+j]=x[j]*(1.f/512);
  }
  for(int j=0;j<8;j++)c[128+j]=q[j]/32768.f;
  c[136]=b.stage/8.f;c[137]=(b.record-b.row)/8.f;c[138]=b.residue/8192.f;
  c[139]=b.pathScore/65536.f*(k!=0);
  c[140]=c[16]*0;c[141]=0;c[142]=0;c[143]=0;
  for(int j=0;j<16;j++){
   c[140]+=c[16+j]*v[j]/128.f;
   c[141]+=c[16+j]*p[j]/64.f;
   c[142]+=c[16+j]*r[j]/128.f;
   c[143]+=c[112+j]*v[j]/128.f;
  }
  if(!b.hist.ongoing){
   c[144]=t[14]/16.f;c[145]=t[15]/4.f;c[146]=len(t[14]-t[15])/4.f;
   c[147]=t[8]/8.f;c[148]=t[9]/4.f;c[149]=len(t[10])/4.f;
   c[150]=len(t[11])/4.f;c[151]=len(t[2]+t[3])/4.f;
   c[152]=t[2]/float(t[0]);c[153]=t[3]/float(t[1]);c[154]=t[2]==0;c[155]=t[3]==0;
   c[156]=len(t[0])*.25f;c[157]=len(t[1])*.25f;c[158]=t[7]/2.f;c[159]=t[14]==t[15];
  }
 }
};
struct Target{
 double H[M][M]{},l[M]{},g[M]{},moment[8]{};
};
struct Buffer{
 alignas(64)float A[M][M]{};int count=0;
 void flush(Target&r){
  if(!count)return;
  for(int j=0;j<M;j++)for(int k=0;k<=j;k++){r.H[j][k]+=A[j][k];A[j][k]=0;}
  count=0;
 }
 void add(const Fold&f,double p,double l,int y,Target&r){
  auto*c=f.c;
  double g=y-p,w=p*(1-p);
  for(int j=0;j<M;j++){
   r.l[j]+=w*l*c[j];r.g[j]+=g*c[j];
   float q=float(w*c[j]);int n=(j+16)&~15;
   #pragma omp simd
   for(int k=0;k<n;k++)A[j][k]+=q*c[k];
  }
  r.moment[0]+=w*l*l;r.moment[1]+=g*l;r.moment[2]+=w;r.moment[3]++;
  r.moment[4]+=fabs(l);r.moment[5]+=g;
  if(++count>=1024)flush(r);
 }
};
}
