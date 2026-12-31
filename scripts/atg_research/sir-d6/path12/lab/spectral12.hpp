#pragma once
#include "phase12.hpp"
namespace spectral12{
constexpr int R=3,K=lagcount(R),F12=48,S12=16;
struct Relation{
 int sum=0,count=0,energy=0,contrast=0,both=0,ni=0,linear=0,norm=0;
 float ema=0,emaN=0;
 void write(int s,int a,int b){
  sum+=s;count++;
  int mu=min(3,a)*min(3,b);energy+=mu*s;contrast+=mu*mu;
  int any=(a>1)||(b>1);ni+=any;both+=any*s;
  linear+=s*(mu+2);norm+=mu+2;
  ema=ema*.875f+s;emaN=emaN*.875f+1;
 }
};
struct History:Window12{
 Relation stats[K]{};
 int shape12(const Code&e)const{
  return e.inside()*8+e.inter()*4+int(e.plane()!=0)*2+int(e.a()>1);
 }
 void features(const Code&e,float*f){
  if(int(e.tu)!=id){reset(e.tu);fill_n(stats,K,Relation{});}
  fill_n(f,F12,0.f);
  const int pos=e.x()+e.y();
  offsets<R>([&](int x,int y,int k){
   int a=val(e.x()+x,e.y()+y),b=val(e.x()-x,e.y()-y);if(!a&&!b)return;
   int r=max(abs(x),abs(y));int family=k<4?k:(r==2?4+(x*y!=0)+(x*y<0):7);
   int sa=sgn(a),sb=sgn(b),v=sa+sb,w=clamp(a,-3,3)+clamp(b,-3,3);
   auto&s=stats[k];
   float est=s.sum/(s.count+8.f);
   int m=min(3,e.a());float a2=s.energy/(s.contrast+32.f);
   float limited=s.linear/(s.norm+32.f);
   float recent=s.ema/(s.emaN+6.f);
   float count=float(s.count)/(s.count+16.f);
   float high=(e.a()>1?v:(abs(a)>1?sa:0)+(abs(b)>1?sb:0));
   float rare=s.both/(s.ni+4.f);
   f[family]+=est*v;
   f[8+family]+=a2*w*m;
   f[16+family]+=recent*v;
   if(k<4)f[24+k]+=v;
   if(k<4)f[28+k]+=v*est*est*est;
   int z=32+(k>=4)*8;
   f[z]+=v*limited;
   f[z+1]+=high*rare;
   f[z+2]+=v*est*count;
   f[z+3]+=v*est*(pos<=4);
   f[z+4]+=v*est*(e.w()!=e.h());
   f[z+5]+=v*est*(e.count()>=8);
   f[z+6]+=v*est*(abs(a)+abs(b)>1);
   f[z+7]+=v*est*(n>48);
  });
 }
 void add(const Code&e,int y){
  int sign=y?-1:1;
  offsets<R>([&](int x,int y0,int k){
   for(int id:{-1,1}){
    int v=val(e.x()+x*id,e.y()+y0*id);
    if(v)stats[k].write(sign*sgn(v),e.a(),abs(v));
   }
  });
  assert(y==e.sign());commit(e);
 }
};
struct Point12{float f[F12];int16_t slot;int8_t y;uint8_t size;};
template<class Fn>void signs12(const Meta&m,Fn fn){
 auto raw=data12(m);auto v=make_unique<History>();
 for(auto e:raw){
  int y=e.sign();auto q=e;q.w2&=~(1u<<16);
  Point12 t{};t.slot=v->shape12(q);v->features(q,t.f);t.y=y;t.size=min(v->n,255);fn(t);
  v->add(e,y);
 }
}
}
