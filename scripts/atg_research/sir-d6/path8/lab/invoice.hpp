#pragma once
#include "fusion7.hpp"
#include "links7.hpp"
namespace fee8{
using namespace path7;
struct Word{uint16_t q,h;};
struct Seen{
 int tag=-1,u=0,last=0,n=0;
 float g=0,h=0;
 void enter(int v,int id){
  if(tag!=id){n=0;g=0;h=0;u=last=v;tag=id;}
 }
 void post(int v,int y,double p){last=v;n++;g+=y-p;h+=p*(1-p);}
};
constexpr int V8=28,T8=8;
inline int band8(int id){return id<445?179:id<837?445:837;}
inline int next8(const Event&e,const Side&s,int t){
 if(t==7)return -1;
 if(t==0){
  auto&v=s.val;int j=band8(e.c);
  int axis=v[2]+v[3];bool l=e.plane==1;
  int rank=l?(axis==0?3:axis<3?2:axis<10?1:0):!axis;
  int off=min(6,int(v[14])-v[15])+1+7*rank;
  return j+90+44+29*(!l)+off;
 }
 return e.c+(t==1?44:t==2?-88:t==3?132:0);
}
inline float clamp8(float r){return clamp(r,-4.f,4.f);}
struct State{
 Seen window[5][1362]{},row[2][128]{};int ticket[5]{};
 float startL=0,step=0,arrival=0,lag=0;
 int sig=-1;
 void mark(int v){
  for(int j=0;j<5;j++)if(v&(32|((1<<j+1)-1)))ticket[j]++;
 }
 void make(const Event&e,const Side&s,int t,int q,float*a){
  int c=e.c,xx=s.val[2],yy=s.val[3];
  for(int j=0;j<5;j++)window[j][c].enter(e.u,ticket[j]);
  auto&u=window[3][c];auto&m=window[0][c];
  int z=next8(e,s,t);
  auto available=[&](int k){return z>=0&&z!=c&&window[k][z].tag==ticket[k];};
  int follow=available(3)?window[3][z].u:512;
  int ctr=available(0)?window[0][z].last:512;
  if(t==0||t==1&&s.val[13]){
   sig=t?0:1;startL=prior[e.u];step=0;arrival=0;lag=0;
  }
  row[0][xx].enter(0,ticket[3]);row[1][yy].enter(0,ticket[3]);
  auto score=[](const Seen&v){return float(v.g/(1.+v.h));};
  auto&d=row[0][xx];auto&b=row[1][yy];
  float base=prior[e.u],core=prior[e.r],res=prior[q];
  float l=prior[u.u],diff=l-base,n=logbin(u.n);
  float alt=prior[follow],old=prior[ctr];
  float fv=available(3)?price[follow][0]:0;
  float x[]={1,res,base-res,core-res,
    diff,prior[window[4][c].u]-base,prior[m.u]-base,prior[u.last]-base,
    n,score(u),score(m),step,
    float(available(3)),alt,float(available(0)),old,
    float(available(3))*(alt-old),fv,arrival,lag,
    float(s.val[14]),float(s.val[15]),float(s.val[8]),float(s.val[9]),
    score(d),score(b),float(e.plane==1&&xx==0),float(e.plane==1&&yy==0)};
  static_assert(size(x)==V8);
  for(int j=0;j<V8;j++)a[j]=clamp8(x[j]);
 }
 void post(const Event&e,const Side&s,int t,int q){
  float p=prob4(q);for(auto&w:window)w[e.c].post(e.u,e.y,p);
  row[0][s.val[2]].post(e.u,e.y,p);row[1][s.val[3]].post(e.u,e.y,p);
  if(t==0){arrival=prior[window[3][e.c].u];lag=arrival-prior[e.u];}
  step+=prior[e.u]-prior[window[3][e.c].u];
 }
};
struct Gram8{
 double g[V8]{},h[V8][V8]{};
 uint64_t n=0,covered=0,changed=0;double raw=0;
 void add(const float*x,int q,int y){
  double p=prob4(q);n++;covered+=x[12]!=0;changed+=x[4]!=0;raw+=price[q][y];
  for(int j=0;j<V8;j++){
   g[j]+=x[j]*(y-p);double w=x[j]*p*(1-p);
   for(int k=0;k<=j;k++)h[j][k]+=w*x[k];
  }
 }
};
constexpr int Scenarios=14,Classes=T8*4;
struct Method8{double w[Classes][V8];};
}
