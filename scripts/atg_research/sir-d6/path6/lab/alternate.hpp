#pragma once
#include "intgate.hpp"
namespace alternate {
using namespace node5;
inline int topRound(int x,int shift){
 int z=x+(1<<(shift-1));return z>=0?z>>shift:-((-z+(1<<shift)-1)>>shift);
}
template<bool Small,int Mode>struct Mirror{
 Node<Small,Mode>&mod;
 int loc[16]{};
 int h[16]{};
 fix3::Bank<Small?10:38> desk;
 a4x::Arc<128> status;
 explicit Mirror(Node<Small,Mode>&m):mod(m){}
 void clear(){fill_n(h,16,0);fill_n(loc,16,0);desk.reset();status.reset();}
 void set(const Position&s){
  fill_n(loc,16,0);
  if(!s.w)return;
  Hint v;v.build(s);
  for(int i=0;i<16;i++){
   for(int j=0;j<16;j++){int r=v.row(j);loc[i]+=mod.lift.term[r][i]*(1<<nibble(mod.lift.exp,r));}
   loc[i]=topRound(loc[i]*int(mod.strength),2);
  }
 }
 int origin=7;
 int step(const Event&e,const Side&w,bool fold){
  Atom a{};a.set(e,w);if(a.pass())return 512;
  if(fold&&a.kind==1){
   if(!status.open)origin=e.role==31?min(6,int(a.r)/72):7;
   if(e.role!=31)a.key[11]=8*origin+(a.key[11]&7);
  }
  int input[16]{};auto&bank=mod.net.weights;
  int64_t sum=0;
  for(int i=0;i<16;i++){
   auto entry=[&](int j){return bank.weight(j,i)*(1<<nibble(bank.exp,j));};
   int d=0;
   for(int j=0;j<F;j++)if(!(Mode==4&&!a.kind&&j>=6&&j<=8))input[i]+=entry(a.in(j));
   for(int j=0;j<4;j++)d+=entry(baseRead+a.out(j));
   if(!a.kind&&Mode!=1&&Mode!=3)input[i]+=loc[i];
   int r=input[i]+h[i];
   if(!a.kind&&(Mode==1||Mode==3))r+=loc[i];
   if(a.kind&&Mode==5)r+=topRound(loc[i],1);
   if(a.kind&&(Mode==2||Mode==3||Mode==4))d+=topRound((i&1?-23:23)*loc[i],9);
   sum+=int64_t(d)*r;
  }
  auto&c=desk.target(e.role);
  auto v=fix3::project(c,e.role==37?512:e.u,a.r,clamp(int(rnd(sum,14)),-48,48));
  int q=rmap(a.r,v.step+status.forecast(a,a4x::Map128));
  status.update(a,phase4(e,w),q,e.y);
  fix3::observe(c,v,q,e.y);
  if(fold&&status.open)return q;
  int slot=a.id*2+e.y,key=8*a.group+2*min(3,int(a.r)/128)+e.y;
  for(int i=0;i<16;i++){
   int l=mod.net.weight(key,i);
   int b=bank.weight(baseWrite+slot,i)*8-rnd(clamp(input[i],-6000,6000)*l,2);
   int k=levels[nibble(bank.alpha,16*slot+i)];
   h[i]=b+rnd(int64_t(k)*(h[i]-b),8);
  }
  return q;
 }
};
template<bool Small,int Mode>void bounds(const Node<Small,Mode>&m,string label,ostream&log){
 int baseMax=0,shiftMax=0,stateMax=0,dirMax=0;
 int64_t dot=0;
 for(int i=0;i<16;i++){
  auto&w=m.net.weights;
  auto high=[&](int a,int b){
   int d=0;
   for(int j=a;j<b;j++){int e=nibble(w.exp,j);assert(e<=7);d=max(d,abs(w.weight(j,i))*(1<<e));}
   return d;
  };
  int b=0,s=0;
  for(int j=0;j<16;j++){
   int z=0;
   for(int k=j*16;k<j*16+16;k++){int e=nibble(m.lift.exp,k);assert(e<=7);z=max(z,abs(int(m.lift.term[k][i]))*(1<<e));}
   s+=z;
  }
  for(int g=0;g<3;g++){
   int r=0;
   for(int j=0;j<12;j++){int k=64*(j<6?j:j+6*g);r+=high(k,k+64);}
   b=max(b,r);
  }
  int f=baseRead+Events;
  int d=high(baseRead,f)+high(f,f+48)+high(f+48,f+80)+high(f+80,f+96)+(23*s+511)/512;
  int reach=1024+(10*min(b+s,6000)+2)/4;
  assert(b+s+reach<32768&&2*reach<32768&&d<32768);
  dot+=int64_t(d)*(b+s+reach);
  baseMax=max(baseMax,b);shiftMax=max(shiftMax,s);dirMax=max(dirMax,d);stateMax=max(stateMax,reach);
 }
 for(int t=0;t<2*Events*16;t++)assert(nibble(m.net.weights.alpha,t)<15);
 assert(dot<INT_MAX);
 log<<label<<','<<baseMax<<','<<shiftMax<<','<<dirMax<<','<<stateMax<<','<<dot<<','<<sizeof(m)<<'\n';
}
}
