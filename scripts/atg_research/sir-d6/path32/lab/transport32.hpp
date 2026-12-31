#pragma once
#include "line32.hpp"
#include "wire30.hpp"
namespace move32 {
using namespace quick28;
constexpr int dim=64,slots=10,tasks=3;
struct View{
 int group=0;
 float local[16]{},signedF[4]{},plain[4]{};
 void init(const Event&e,const Side&s,const local32::Signal&v){
  assert(v.valid&&v.sum()==s.val[14]&&v.count()==s.val[15]);auto*t=s.val;auto*r=v.x;
  group=5*local32::Grid::nst(e)+min(4,int(t[12]));
  auto ratio=[](int x,int y){return float(x-y)/float(1+x+y);};
  auto sign=[](int x){return float((x>0)-(x<0));};
  int x=t[2],y=t[3],m=t[14],o=t[15],near=r[0]+r[3],far=r[1]+r[4];
  if(group<5){
   signedF[0]=ratio(x,y);
   signedF[1]=ratio(r[0]+r[1],r[3]+r[4]);
   signedF[2]=ratio(r[0],r[3]);
   signedF[3]=float(!y)-float(!x);
  }else{
   signedF[0]=ratio(x,y);
   signedF[1]=ratio(r[0]+r[1],r[3]+r[4]);
   signedF[2]=ratio(r[0],r[4]);
   signedF[3]=float(!y)-float(!x);
  }
  plain[0]=1;plain[1]=float(len(x+y+1))*.5f-1.5f;
  plain[2]=float(len(m+1))*.5f-1.f;plain[3]=ratio(near,far);
  int j=0;for(float w:plain)local[j++]=w;
  local[j++]=o*.5f-1.f;local[j++]=ratio(2*r[2],near);
  local[j++]=float(t[6])/8-1;local[j++]=float(t[8])/4-1;
  local[j++]=signedF[0]*signedF[1];local[j++]=signedF[2]*signedF[3];
  local[j++]=sign(x-y)*(float(r[0]>0)-float(r[3]>0));local[j++]=ratio(t[4],t[5])*signedF[1];
  local[j++]=float(!x)+float(!y);local[j++]=float(abs(x-y))/(x+y+1);
  local[j++]=float((e.extra.quality&31)-10)/8;local[j++]=float(e.extra.quality>>5);
  assert(j==16);
 }
};
struct Lane {
 float a[4]{},b[4]{},c[4]{},k[4]{},v=0;
 void add(const View&m,int q,int y){
  float p=(q+.5f)/512,err=y-p;
  for(int j=0;j<4;j++){
   a[j]+=err*m.plain[j];b[j]+=err*m.signedF[j];
   c[j]=c[j]*.875f+err*m.plain[j];k[j]=k[j]*.875f+err*m.signedF[j];
  }
  v+=p*(1-p);
 }
};
struct alignas(32) Basis{
 float x[dim];
 void set(const View&u,const Lane&h,int q){
  float norm=1.f/(1.f+.125f*h.v);
  memcpy(x,u.local,16*sizeof(float));
  for(int j=0;j<4;j++){
   for(int l=0;l<4;l++){
    x[16+4*j+l]=u.plain[j]*h.a[l]*norm;
    x[32+4*j+l]=u.signedF[j]*h.b[l]*norm;
   }
   x[48+j]=u.plain[j]*h.c[j];
   x[52+j]=u.signedF[j]*h.k[j];
  }
  x[56]=float(q-256)/128.f;x[57]=x[56]*x[56]-.5f;
  x[58]=h.v/(h.v+2.f);x[59]=h.a[0]*x[56]*norm;
  for(int j=0;j<4;j++)x[60+j]=u.signedF[j]*h.b[j];
 }
 inline int shift(const float*w)const{
  __m256 a=_mm256_setzero_ps();
  for(int j=0;j<dim;j+=8)a=_mm256_fmadd_ps(_mm256_load_ps(x+j),_mm256_load_ps(w+j),a);
  auto u=_mm_add_ps(_mm256_castps256_ps128(a),_mm256_extractf128_ps(a,1));
  u=_mm_add_ps(u,_mm_movehl_ps(u,u));u=_mm_add_ss(u,_mm_shuffle_ps(u,u,1));
  return clamp<int>(lrintf(_mm_cvtss_f32(u)), -2048,2048);
 }
};
struct alignas(32) Gram{
 double h[dim][dim]{},g[dim]{};
 void observe(const Basis&b,double u,double v){
  for(int j=0;j<dim;j++){
   double z=b.x[j];if(!z)continue;
   g[j]+=u*z;auto a=_mm256_set1_pd(z*v);
   for(int k=0;k<=j;k+=4)_mm256_store_pd(h[j]+k,_mm256_fmadd_pd(a,_mm256_cvtps_pd(_mm_load_ps(b.x+k)),_mm256_load_pd(h[j]+k)));
  }
 }
};
struct Fit{Basis w[tasks][slots];};
struct State{
 Lane history[tasks];Lane snapshot[tasks];
 void begin(){for(int i=0;i<tasks;i++)history[i]=snapshot[i]=Lane{};}
 void entry(){for(int i=0;i<tasks;i++)snapshot[i]=history[i];}
};
}
