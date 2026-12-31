#pragma once
#include "affine.hpp"
static_assert(H==16);
struct alignas(16) SignedRow{int8_t q[H];};
struct alignas(16) Gate{uint8_t q[H];};
struct State{
 int16_t h[H]{};
 void reset(){*this=State{};}
};
static_assert(sizeof(State)==32);
inline int64_t rnd(int64_t q,int b){return q<0?-((-q+(int64_t(1)<<(b-1)))>>b):((q+(int64_t(1)<<(b-1)))>>b);}
inline int rmap(int row,int delta){
 int k=clamp(delta,-48,48);
 if(row==512){
  if(k==0)return 512;
  if(k<0)return 511-int(e10::oddsRow(256,48-k));
  row=256;
 }
 return int(e10::oddsRow(row,k+48));
}
struct IntModel{
 SignedRow w[baseGate]{};
 Gate a[2*Events]{};
 uint8_t shift[baseWrite]{};
 inline int row(const State&s,const Atom&f)const{
  if(f.pass())return f.r;
  int x[H],v[H]{};
  for(int i=0;i<H;i++)x[i]=s.h[i];
  for(int j=0;j<F;j++){
   int k=f.in(j);int weight=1<<shift[k];
   for(int i=0;i<H;i++)x[i]+=weight*w[k].q[i];
  }
  for(int j=0;j<4;j++){
   int k=baseRead+f.out(j);int weight=1<<shift[k];
   for(int i=0;i<H;i++)v[i]+=weight*w[k].q[i];
  }
  int64_t step=0;for(int i=0;i<H;i++)step+=int64_t(x[i])*v[i];
  return rmap(f.r,int(rnd(step,14)));
 }
 inline void commit(State&s,const Atom&f,int y)const{
  if(f.pass())return;
  int t=f.id*2+y;
  for(int i=0;i<H;i++){
   int old=s.h[i],u=8*w[baseWrite+t].q[i],k=a[t].q[i];
   s.h[i]=int16_t(u+rnd(k*(old-u),8));
  }
 }
 void dump(string file)const{
  ofstream f(file,ios::binary);f.write((char*)w,sizeof w);f.write((char*)a,sizeof a);f.write((char*)shift,sizeof shift);f.close();assert(f);
 }
 void load(string file){
  ifstream f(file,ios::binary);
  f.read((char*)w,sizeof w);f.read((char*)a,sizeof a);f.read((char*)shift,sizeof shift);
  assert(f&&f.peek()==EOF);
  for(auto x:shift)assert(x<=7);
 }
 void make(const Model&m,int precision,int gateBits,bool block){
  assert(precision==4||precision==8);
  for(int i=0;i<baseWrite;i++){
   float c=i>=baseRead?float(.75*16/log(2.)*16):1024.f;int high=(1<<(precision-1))-1;
   float mx=0;for(auto v:m.x[i].z)mx=max(mx,abs(v)*c);
   int sh=0;while(sh<7&&mx>high*(1<<sh))sh++;
   if(!block)sh=i>=baseRead?3:5;
   shift[i]=sh;
   for(int j=0;j<H;j++)w[i].q[j]=clamp(lround(m.x[i].z[j]*c/(1<<sh)),long(-high),long(high));
  }
  for(int i=0;i<2*Events;i++)for(int j=0;j<H;j++){
   int high=(1<<(precision-1))-1,scale=precision==4?16:1;
   int v=clamp(lround(128.*smooth(m.x[baseWrite+i].z[j])/scale),long(-high),long(high));
   w[baseWrite+i].q[j]=scale*v;
   int k=clamp(lround(128.*(1+smooth(m.x[baseGate+i].z[j]))),0L,255L);
   if(gateBits==4){
    constexpr int levels[]={0,2,4,8,16,32,64,128,192,224,240,248,252,254,255};
    int best=0;for(int z:levels)if(abs(z-k)<abs(k-best))best=z;k=best;
   }
   a[i].q[j]=k;
  }
 }
};
static_assert(sizeof(IntModel)==D6N*16+baseWrite);
