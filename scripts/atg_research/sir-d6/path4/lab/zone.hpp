#pragma once
#include "base4.hpp"
constexpr int D=48;
constexpr const char* lbl[D]={
"massOcc","stepNZ","gtNZ","pstate","widthX","heightY","corner","xy",
"last","radius","gap","rem","ctx","DQ","layerQ","plane",
"rightDown","axisPair","diag","nearFar","horizontal","vertical","quad","nearOcc",
"causalDiag","outer","ring","recent","last2","recentGap","contrast","localRange",
"sumRat","along","nxny","mxmy","scanSig","scanMag","scanMean","lineMean",
"planeDiff","planePair","DC","edge2","peakAxis","n5shape","lineCount","cg"
};
inline int logp(int a){return min(7,len(max(0,a)));}
struct Zone{
 U buf[128][128]{},prev[128][128]{};
 int nx[128]{},ny[128]{},sx[128]{},sy[128]{};
 int seen=0,nz=0,mag=0,prior0=0,prior1=0,zeros=0,bx=0,by=0,cg=0,plane=0;
 bool cross=false,waiting=true;
 void clear(){*this=Zone{};}
 void begin(const Event&e,const Side&z){
  if(z.flag&32)clear();
  if(z.flag&8)waiting=true;
  if(z.flag&16)cg=0;
  if(e.role==30)cg=1;
  if(waiting&&which(e)>=0){
   cross=plane==2&&e.plane==3;
   if(cross)for(int i=0;i<by;i++)for(int j=0;j<bx;j++)prev[i][j]=buf[i][j];
   for(int i=0;i<by;i++)memset(buf[i],0,bx);
   fill_n(nx,bx,0);fill_n(sx,bx,0);fill_n(ny,by,0);fill_n(sy,by,0);
   if(z.val[0]!=bx||z.val[1]!=by)cross=false;
   bx=z.val[0];by=z.val[1];plane=e.plane;
   seen=nz=mag=prior0=prior1=zeros=0;waiting=false;
  }
 }
 inline void post(const Event&e,const Side&z){
  int j=phase4(e,z);
  if(j>=0&&(!e.y||j==7)){
   int x=z.val[2],y=z.val[3],q=j+e.y;
   assert(x<bx&&y<by);
   buf[y][x]=q;
   seen++;mag+=q;nz+=(q>0);
   nx[x]+=q>0;ny[y]+=q>0;sx[x]+=q;sy[y]+=q;
   prior1=prior0;prior0=q;zeros=q?0:zeros+1;
  }
 }
 void describe(const Event&e,const Side&z,U*d)const{
  auto*t=z.val;
  int w=t[0],h=t[1],x=t[2],y=t[3],u=t[4],v=t[5],s=t[6],n=t[8],g=t[9],mass=t[14],occ=t[15];
  assert(w==bx&&h==by&&x<w&&y<h&&w<=128&&h<=128);
  auto at=[&](int a,int b){return (unsigned(x+a)<unsigned(w)&&unsigned(y+b)<unsigned(h))?int(buf[y+b][x+a]):0;};
  int a=at(1,0),b=at(0,1),c=at(2,0),f=at(0,2),l=at(1,1),r=at(1,-1),p=at(-1,1);
  int high=max({a,b,c,f,l}),sum=a+b+c+f+l,k=0;
  d[k++]=pack(occ,logp(mass-occ));d[k++]=pack(s/2,n);d[k++]=pack(n,g);d[k++]=e.r/8;
  d[k++]=pack(logp(w),logp(x));d[k++]=pack(logp(h),logp(y));d[k++]=pack(quant(x,w),quant(y,h));d[k++]=pack(logp(x),logp(y));
  d[k++]=pack(3+x-u,3+y-v);d[k++]=pack(logp(x+y),logp(u+v));d[k++]=pack(logp(t[11]),logp(x+y));d[k++]=pack(logp(t[10]),s/2);
  d[k++]=e.c%64;d[k++]=pack(t[7]&7,2*(t[7]>>3)+t[13]);d[k++]=pack(z.layer,e.extra.quality/4);d[k++]=pack(e.plane,2*cg+(n>0));
  d[k++]=pack(a,b);d[k++]=pack(logp(a+c),logp(b+f));d[k++]=pack(l,logp(a+b));d[k++]=pack(logp(a+b),logp(c+f+l));
  d[k++]=pack(a,c);d[k++]=pack(b,f);
  d[k++]=(a>0)+2*(b>0)+4*(c>0)+8*(f>0)+16*(l>0)+32*((p+r)>0);d[k++]=pack((a>0)+(b>0),occ);
  d[k++]=pack(p,r);d[k++]=pack(at(2,-2),at(-2,2));d[k++]=pack(logp(at(0,3)+at(1,2)+at(2,1)+at(3,0)),logp(sum));
  d[k++]=pack(prior0,prior1);d[k++]=pack(logp(prior0+prior1),logp(sum));
  d[k++]=pack(logp(zeros),logp(x+y));d[k++]=pack(high,logp(sum-high));d[k++]=pack(high,occ);
  d[k++]=pack(quant(a+b,sum),occ);d[k++]=pack(quant(a+c,sum),quant(x,x+y));
  d[k++]=pack(logp(nx[x]),logp(ny[y]));d[k++]=pack(logp(sx[x]),logp(sy[y]));
  d[k++]=pack(logp(seen),quant(nz,seen));d[k++]=pack(logp(seen),logp(mag));d[k++]=pack(quant(nz,seen),quant(nz,mag));
  d[k++]=pack(quant(nx[x],sx[x]),quant(ny[y],sy[y]));
  d[k++]=cross?8+prev[y][x]:0;d[k++]=pack(cross?prev[y][x]:0,occ);
  d[k++]=pack(min(x,3)+4*(x>u),min(y,3)+4*(y>v));
  d[k++]=pack((x==0)+2*(y==0)+4*int(x<y),logp(x+y));
  d[k++]=pack((high>0)+2*(a+c>=b+f)+4*(x<y),high);
  d[k++]=pack(occ,(a>1)+2*(b>1)+4*(l>1));d[k++]=pack(logp(nx[x]+ny[y]),logp(nz));d[k++]=pack(cg+2*(n==0),s);
  assert(k==D);for(int i=0;i<D;i++)assert(d[i]<64);
 }
};

