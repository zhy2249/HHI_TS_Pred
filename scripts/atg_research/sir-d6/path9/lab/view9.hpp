#pragma once
#include "compact8.hpp"
#include "links7.hpp"
namespace future9{
using namespace path7;
using namespace path8;
constexpr int Len=16;
constexpr double unit=M_LN2/1024.;
using Actors=Reader8<true>;
struct View{
 int16_t x[Len],v[Len];
 int16_t id;uint16_t q;
 int8_t y;uint8_t mode;
 static int gate(const Reduced&net,int id,int k){return levels[nibble(net.alpha,16*id+k)];}
 static int term(const Reduced&net,int id,int k){return int(int8_t(net.terms[16*(baseWrite+id)+k]));}
 void set(Actors&p,int r,int bit){
  auto&a=p.word;auto&n=p.net;
  auto d=n.expand(baseRead+a.id);
  for(int k=1;k<4;k++)d=_mm256_add_epi16(d,n.expand(baseRead+a.out(k)));
  if(a.kind)d=_mm256_add_epi16(d,p.projected);
  _mm256_storeu_si256((__m256i*)v,d);
  q=r;y=bit;mode=a.kind;
  id=(a.kind==1&&y&&p.hist.part<7)?-1:code6(a.id,y);
  if(id<0)return;
  auto row=keyRow(4,a,y);
  alignas(32) int16_t f[Len];_mm256_store_si256((__m256i*)f,p.feed);
  for(int k=0;k<Len;k++){
   int c=int(nibble(n.code,row*16+k))-5;
   int u=int(rnd(clamp(int(f[k]),-6000,6000)*c,2));
   int val=int(p.state.h[k])+u;
   assert(abs(val)<32768);x[k]=val;
  }
 }
};
struct Pulse{
 double w[Len]{},g[Len]{};
 void absorb(const View&v){
  double p=prob4(v.q);double g0=(v.y-p)*unit,h=p*(1-p)*unit*unit;
  for(int k=0;k<Len;k++){
   double z=v.v[k];w[k]+=z*(z*h);g[k]+=z*g0;
  }
 }
};
struct Cost{
 double mass=0,mean=0,square=0,score=0,mix=0;
 inline void push(double w,double x,double g){
  mass+=w;mean+=w*x;square+=w*x*x;score+=g;mix+=g*x;
 }
};
struct Sweep{
 Cost stats[4][Keep][Len]{};
 uint64_t paths[3]{},hist[Keep]{},events=0;
 void add(const vector<View>&v,const Reduced&net){
  Pulse next,future,shorter;
  for(int i=int(v.size())-1;i>=0;){
   int j=i;const auto&b=v[i];int tag=b.id;assert(tag>=0&&tag<Keep);Pulse cur;
   while(true){
    cur.absorb(v[j]);j--;
    if(j<0||v[j].id>=0)break;
   }
   paths[b.mode]++;hist[tag]++;events+=i-j;
   for(int k=0;k<Len;k++){
    double x=b.x[k]/256.;
    stats[0][tag][k].push(1.,x,0.);
    stats[1][tag][k].push(next.w[k],x,next.g[k]);
    stats[2][tag][k].push(shorter.w[k],x,shorter.g[k]);
    stats[3][tag][k].push(future.w[k],x,future.g[k]);
    double a=View::gate(net,tag,k)/256.;
    future.g[k]=cur.g[k]+a*future.g[k];
    future.w[k]=cur.w[k]+a*a*future.w[k];
    shorter.g[k]=cur.g[k]+.75*a*shorter.g[k];
    shorter.w[k]=cur.w[k]+.75*a*a*shorter.w[k];
   }
   next=cur;i=j;
  }
 }
};
}
