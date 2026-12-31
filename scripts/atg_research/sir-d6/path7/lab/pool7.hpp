#pragma once
#include "node7.hpp"
namespace path7 {
constexpr int K=16,V=4,Types=V*6*4;
struct Code7 {int8_t a[V][K];};
struct Base7 {int8_t w[D][K];};
struct Head7 {int8_t v[Tasks][2*K];};
struct Pool7 {
 vector<Base7>w;
 Pool7():w(get7<Base7>("path7/work/basis7.s8",V)){}
 static int rn(int64_t a,int64_t b){return int(a<0?-((-a+b/2)/b):((a+b/2)/b));}
 inline void encode(const Point*rows,int size,Code7&result)const{
  int a[V][K]{};
  for(int i=0;i<size;i++){
   auto&z=rows[i];
   int one=rn(16*(2*int64_t(z.one)-z.n),z.n);
   int delta=clamp(rn(int64_t(z.g*16777216.),1048576+int64_t(z.h*1048576.)),-48,48);
   for(int f=0;f<V;f++){
    auto&p=w[f].w;
    for(int k=0;k<K;k++)a[f][k]+=16*p[z.t][k]+one*p[Tasks+z.t][k]+delta*p[2*Tasks+z.t][k];
   }
  }
  for(int f=0;f<V;f++)for(int k=0;k<K;k++)result.a[f][k]=int8_t(clamp(fix3::roundi(a[f][k],7),-127,127));
 }
 void visit(const Source&source,int j,vector<Code7>&memo,int x[V][2*K])const{
  auto&links=source.links[j];
  for(int f=0;f<V;f++)for(int k=0;k<K;k++){
   x[f][k]=links.west>=0?memo[links.west].a[f][k]:0;
   x[f][k+K]=links.north>=0?memo[links.north].a[f][k]:0;
  }
 }
 void publish(const Source&source,int j,vector<Code7>&memo)const{
  encode(source.flat.data()+source.offset[j],source.offset[j+1]-source.offset[j],memo[j]);
 }
};
struct Curv7 {
 double a[Tasks][2*K+1][2*K]{};
 inline void add(const Point&u,const int*x){
  auto&b=a[u.t];
  for(int k=0;k<2*K;k++){
   if(!x[k])continue;
   b[2*K][k]+=u.g*x[k];
   double d=u.h*x[k];
   for(int j=0;j<=k;j++)b[k][j]+=d*x[j];
  }
 }
};
}
