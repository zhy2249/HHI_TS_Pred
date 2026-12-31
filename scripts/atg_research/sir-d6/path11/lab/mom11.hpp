#pragma once
#include "trace11.hpp"
namespace fit11 {
constexpr int d11=56,short11=8;
struct Phi11{
 float f[d11]{};
 inline void read(Flat9<false,false>&p,const Event&e,int row){
  auto&a=p.word;
  auto dir=p.net.expand(baseRead+a.id);
  for(int i=1;i<4;i++)dir=_mm256_add_epi16(dir,p.net.expand(baseRead+a.out(i)));
  if(a.kind)dir=_mm256_add_epi16(dir,p.projected);
  auto v=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)p.net.move[96+a.group]));
  dir=_mm256_add_epi16(dir,_mm256_mulhrs_epi16(_mm256_mullo_epi16(v,_mm256_set1_epi16(clamp(p.correction,-16,16))),_mm256_set1_epi16(2944)));
  alignas(32)int16_t x[16],u[16];_mm256_store_si256((__m256i*)x,p.feed);_mm256_store_si256((__m256i*)u,dir);
  float old=e.role==37?0:prior[e.u],z=e.role==37?0:prior[e.r]-old;
  f[0]=1;f[1]=clamp(old*.5f,-2.f,2.f);f[2]=clamp(2*z,-2.f,2.f);
  f[3]=p.stage/12.f;f[4]=p.filter.shift/6.f;f[5]=(p.last.step-p.stage)/4.f;
  f[6]=float(p.edge.read(p.t,p.map))/4.f;f[7]=4.f*(prior[row]-prior[p.row]);
  for(int j=0;j<16;j++){
   f[8+j]=(x[j]+p.state.h[j])/512.f;
   f[24+j]=u[j]/64.f;
   f[40+j]=f[8+j]*f[24+j];
  }
 }
};
struct Packet{
 uint16_t task,n;unsigned frame;
 float g[d11],cov[d11*(d11+1)/2];
};
struct Sufficient11{
 int n=0;float g[d11]{},m[d11][d11]{};
 inline void add(const Phi11&z,int row,int y){
  float p=prob4(row),h=p*(1-p),r=float(y)-p;n++;
  for(int i=0;i<d11;i++){
   g[i]+=r*z.f[i];float b=h*z.f[i];
   #pragma omp simd
   for(int j=0;j<=i;j++)m[i][j]+=b*z.f[j];
  }
 }
 void output(int tag,int frame,vector<Packet>&buf){
  if(!n)return;
  auto&v=buf.emplace_back();v.task=tag;v.frame=frame;v.n=n;int k=0;
  for(int i=0;i<d11;i++){v.g[i]=g[i];for(int j=0;j<=i;j++)v.cov[k++]=m[i][j];}
  *this={};
 }
};
}
