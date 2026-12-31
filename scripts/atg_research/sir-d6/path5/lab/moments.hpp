#pragma once
#include "path.hpp"
namespace p5 {
struct Cell5{int id=0,s=0,q=0;};
struct Moment{
 int links=0,xy=0,cross=0,ss=0,den=0;
 void update(int a,int b){
  int x=min(3,abs(a)),y=min(3,abs(b));
  links++;xy+=marks::sgn(a*b);cross+=x*y*marks::sgn(a*b);
  ss+=(x>1&&y>1);den+=x*x+y*y;
 }
};
constexpr int K=22;
const char*const hint[K]={"near","near2","aligned","causal","weighted","soft","mass","diff","power","confidence","shape","rough","residual","count","minabs","single","alias","steady","trust","raw","strand","far"};
struct Local{
 int id=0,n=0,w=0,h=0;
 Cell5 plane[134][134]{};
 Moment p[4]{};
 void reset(const Entry&e){
  ++id;n=0;w=e.w;h=e.h;fill_n(p,4,Moment{});
 }
 Cell5&at(const Entry&e,int x,int y){return plane[e.y+2+y][e.x+2+x];}
 inline int cls(int dx,int dy){return !dx?0:!dy?1:dx==dy?2:3;}
 void post(const Entry&e){
  if(!e.sign())return;
  int a=min(8,int(e.mag))*signedval(e.ybit);auto&c=at(e,0,0);
  assert(c.id!=id);c={id,a,e.q};n++;
  for(int v=-1;v<=1;v++)for(int u=-1;u<=1;u++)if(u||v){
   auto&b=at(e,u,v);if(b.id==id)p[cls(u,v)].update(a,b.s);
  }
 }
 void compute(float*out,const Entry&e){
  assert(w==e.w&&h==e.h);
  float m=0,u=0,z=0,v1=0,axis=0,diag=0,x2=0,y2=0,pair=0,amp=0,peak=0,edge=0;
  float d=0,st=0,a0=0;int k=0;
  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)if(i||j){
   auto r=at(e,i,j);
   auto&b=p[cls(i,j)];
   float rho=b.xy/(b.links+8.f);a0+=rho*rho;
   if(r.id!=id)continue;
   int sign=marks::sgn(r.s),ab=min(abs(r.s),3);
   float c=rho*sign,t=c*ab;
   x2+=rho*rho;y2+=t*t;m+=c;u+=t;z+=sign*2*b.cross/(24.f+b.den);v1+=sign*b.xy/(b.links+24.f);
   (i*j==0?axis:diag)+=c;
   if(abs(c)>abs(peak))peak=c;
   float q=c*c;d+=q*(ab-1);st+=q*(ab-2);amp+=ab;edge+=sign*(ab-1);pair+=sign;k++;
  }
  float a[]={m,u,z,v1,axis,diag,m*m-x2,u*u-y2,z*z-y2*.25f,m*m-a0,u*u-a0,x2,d,st,float(k),peak,pair,m*m+u*u*.25f,amp,a0,edge,axis*diag};
  copy_n(a,K,out);
 }
};
}

