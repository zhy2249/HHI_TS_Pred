#pragma once
#include "path.hpp"
namespace p5{
constexpr int F5=32;
const char*features[F5]={"tu","level","sig","slope","mean8","mean64","mean2","age","band","radius","angle","line1","line2","grid","grid4","norm16","low","spoke","margin","rise","mean","coupling","discrete","passing","gradient","tilt","gain","tail","decay","rank","prior","smooth"};
struct Gain{
 float g=0,h=0;
 void add(float d,float s){g+=d;h+=s;}
 void mix(float d,float s,float v){g+=d-v*g;h+=s-v*h;}
 float rate(float c=4)const{return g/(c+h);}
};
struct Unit{
 Gain end,all,zero,high,medium,quick,slow,axis[2],slope[2],band[8],radius[8],angle[8],grid[16],box[4],lines[2][128],longer[2][128],side[2];
 int n=0,last=0,nz=0,tail=0;float dg=0,dh=0,hz=0,gz=0;int gap=0,more=0;
 void reset(){*this=Unit{};}
 void eval(const Entry&e,float *y){
  int i=quant(e.x,e.w),j=quant(e.y,e.h);
  int r=min(7,(i+j)/2),a=quant(i,i+j),xx=e.x,yy=e.y,b=(i>>1)*4+(j>>1);
  float k1=lines[0][xx].rate(),k2=lines[1][yy].rate();
  float sx=longer[0][xx].rate(),sy=longer[1][yy].rate();
  float w=all.rate();
  float widthNorm=2.f*i/7-1,heightNorm=2.f*j/7-1;
  float xy=axis[0].rate()*widthNorm+axis[1].rate()*heightNorm;
  float size0=medium.rate(),first=zero.rate(),next=high.rate();
  float an=(r-3.5f)*.25f;
  float near=0;
  if(xx>0)near+=lines[0][xx-1].rate();if(xx+1<e.w)near+=lines[0][xx+1].rate();
  if(yy>0)near+=lines[1][yy-1].rate();if(yy+1<e.h)near+=lines[1][yy+1].rate();
  float z[F5]={w,next,first,xy,size0,slow.rate(),quick.rate(),end.rate(1.f),band[max(i,j)].rate(),radius[r].rate(),angle[a].rate(),k1,k2,grid[b].rate(),box[(i>>2)*2+(j>>2)].rate(),all.rate(16),
   w/(1+all.h*.125f),k1+k2,first-next,size0-w,(nz-.5f*n)/(n+3.f),gx(e)*w,xy+w,near,k1+k2-2*w,an*w,sx+sy,side[last>0].rate(),size0-quick.rate(),float(clamp(gap-1,-1,8))*.25f,float(2*prob4(e.q)-1.)*w,near+2.f*(k1+k2)};
  copy_n(z,F5,y);
 }
 static float gx(const Entry&e){return (int(e.x)*2-e.w)/float(e.w)-(int(e.y)*2-e.h)/float(e.h);}
 void post(const Entry&e){
  double p=prob4(e.q),d=e.ybit-p,s=p*(1.-p);
  if(e.starts())dg=dh=gz=hz=0;
  dg+=d;dh+=s;
  if(e.j==0){gz+=d;hz+=s;}
  if(!e.ends())return;
  int i=quant(e.x,e.w),j=quant(e.y,e.h);
  int a=quant(i,i+j),b=(i>>1)*4+(j>>1),mag=e.j+e.ybit;
  all.add(dg,dh);zero.add(gz,hz);high.add(dg-gz,dh-hz);end={dg,dh};
  quick.mix(dg,dh,.5f);medium.mix(dg,dh,.125f);slow.mix(dg,dh,.015625f);
  float xx=2.f*i/7-1,yy=2.f*j/7-1;
  axis[0].add(dg*xx,dh*xx*xx);axis[1].add(dg*yy,dh*yy*yy);
  band[max(i,j)].add(dg,dh);radius[(i+j)/2].add(dg,dh);angle[a].add(dg,dh);
  grid[b].add(dg,dh);box[(i>>2)*2+(j>>2)].add(dg,dh);
  lines[0][e.x].add(dg,dh);lines[1][e.y].add(dg,dh);
  longer[0][e.x].mix(dg,dh,.25f);longer[1][e.y].mix(dg,dh,.25f);
  side[last>0].add(dg,dh);n++;nz+=mag>0;gap=mag>0?0:gap+1;more+=mag>1;last=mag;
 }
};
}
