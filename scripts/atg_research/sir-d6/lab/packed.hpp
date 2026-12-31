#pragma once
#include "q16.hpp"
// Exact half-away-from-zero right shift for signed arguments and its tie-to-zero complement.
inline int divround(int x,int n,bool inward){
 if(!n)return x;
 int b=(1<<(n-1))-int(inward);
 return x<0?-((-x+b)>>n):(x+b)>>n;
}
inline int retentionShift(int x,int index){
 if(!index)return 0;
 return index<8?divround(x,8-index,false):x-divround(x,index-6,true);
}
const int levels[15]={0,2,4,8,16,32,64,128,192,224,240,248,252,254,255};
inline int nibble(const U*ptr,int k){return (ptr[k/2]>>((k&1)*4))&15;}
inline void pairValue(U*ptr,int k,int v){assert(0<=v&&v<16);ptr[k/2]|=v<<((k&1)*4);}
template<bool Four>struct BitBank{
 U alpha[Events*H]{},exp[baseWrite/2]{};
 U terms[(Four?baseGate*H/2:baseGate*H)]{};
 int weight(int k,int i)const{
  int index=k*H+i;
  if constexpr(Four)return (nibble(terms,index)-7)*(k>=baseWrite?16:1);
  else return terms[index]<128?terms[index]:int(terms[index])-256;
 }
 void pack(const IntModel&source){
  for(int k=0;k<baseWrite;k++)pairValue(exp,k,source.shift[k]);
  for(int k=0;k<baseGate;k++)for(int i=0;i<H;i++){
   int u=source.w[k].q[i],j=k*H+i;
   if constexpr(Four){int v=k>=baseWrite?u/16:u;pairValue(terms,j,v+7);}else terms[j]=U(u);
   assert(weight(k,i)==u);
  }
  for(int k=0;k<2*Events;k++)for(int i=0;i<H;i++){
   int ix=find(begin(levels),end(levels),source.a[k].q[i])-begin(levels);assert(ix<15);
   pairValue(alpha,k*H+i,ix);
  }
 }
 int read(const State&s,const Atom&f)const{
  if(f.pass())return f.r;
  int64_t val=0;
  for(int i=0;i<H;i++){
   int u=s.h[i],v=0;
   for(int j=0;j<F;j++){int k=f.in(j);u+=weight(k,i)*(1<<nibble(exp,k));}
   for(int j=0;j<4;j++){int k=baseRead+f.out(j);v+=weight(k,i)*(1<<nibble(exp,k));}
   val+=int64_t(u)*v;
  }
  return rmap(f.r,int(rnd(val,14)));
 }
 void write(State&s,const Atom&f,int y)const{
  if(f.pass())return;
  int k=f.id*2+y;
  for(int j=0;j<H;j++){
   int u=8*weight(baseWrite+k,j);
   int t=nibble(alpha,k*H+j);
   int x=u+retentionShift(int(s.h[j])-u,t);
   assert(t<15&&abs(x)<=1024);s.h[j]=int16_t(x);
  }
 }
};
