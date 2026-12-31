#pragma once
#include "income21.hpp"
namespace update21 {
using namespace share21;
constexpr int M21=16,Actions=48,Cols=16*M21;
struct Split21{
 int8_t mask[20][30];
 void init(){
  ifstream f("path21/work/signs.data",ios::binary);
  f.read((char*)mask,sizeof mask);assert(f&&f.peek()==EOF);
 }
 int read(const run16::Tape&t,const Event&e,int pos)const{
  if(e.role==37)return 0;
  int g=st2::family[e.c],s=0;
  list21 a{};a.build(t,g,e.role,pos);
  for(int i=0;i<prior16::width[g];i++)s+=mask[g][i]*a.terms[i];
  return clamp(s,-192,192);
 }
};
static inline int center(int s,int t){return std::clamp(addr14::rd(355*(s+4*t),9),-128,128);}
static inline int tern(int s){return std::clamp(addr14::rd(355*s,9),-128,128);}
static inline int latent(int x){return x==512?512:2*x+1;}
static inline int step8(int q){return (latent(q)+8)>>4;}
struct Query21{
 int value[16];int y;
 void set(int base,int row,int full,int amount,int k,int v,int d,int truth){
  y=truth;
  value[0]=64;
  value[1]=64*y-step8(row);
  value[2]=64*y-step8(base);
  value[3]=64*y-step8(full);
  value[4]=64*y-8-16*min(3,row>>7);
  for(int i=5;i<=14;i++)value[i]=0;
  value[5+y]=v;
  value[7+y]=center(amount,k);
  value[9+y]=tern(amount);
  value[11+y]=d;
  value[13+y]=64;
  value[15]=0;
 }
};
struct R21{
 double gain[Cols]{},Gram[Cols][Cols]{};
 double samples=0,visits=0;
 void add(const Query21&w,const int16_t*f,const int16_t*target,const double*sig,const double*psi,const double O[16][16],bool event){
  // F rows act in units of target-space integers. Last coordinate holds the reference correction.
  alignas(64) double z[16][16]{};
  for(int j=0;j<16;j++){
   for(int l=0;l<5;l++)z[j][l]=-double(f[j])*w.value[l]*(1./256.);
   for(int l=5;l<15;l++)z[j][l]=w.value[l]*(1./8);
   z[j][15]=target[j];
   for(int l=0;l<16;l++)z[j][l]*=(1.-sig[j]);
   for(int l=0;l<16;l++)gain[16*j+l]+=psi[j]*z[j][l];
  }
  visits++;
  if(!event)return;
  samples++;
  for(int j=0;j<16;j++)for(int l=0;l<16;l++){
   double a=32.*z[j][l];if(!a)continue;
   auto q=Gram[16*j+l];
   for(int i=0;i<=j;i++){
    double b=a*O[j][i];
    #pragma omp simd
    for(int k=0;k<16;k++)q[i*16+k]+=b*z[i][k];
   }
  }
 }
 void combine(const R21&b){
  samples+=b.samples;visits+=b.visits;
  for(int j=0;j<Cols;j++){
   gain[j]+=b.gain[j];
   for(int l=0;l<Cols;l++)Gram[j][l]+=b.Gram[j][l];
  }
 }
};
static_assert(sizeof(R21)==(2+Cols+Cols*Cols)*8);
}
