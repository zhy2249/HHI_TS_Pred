#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>
#include <cmath>
namespace tq2 {
struct Point {
 uint16_t c,r,fast,slow,first,second,span,xEnd,yEnd,mask,position,mass,occupied,groupIndex;
 uint8_t phase,inter,channel,plane,kind,state,x,y,step,nz,group,edge,signs,qtdepth,prediction;
 uint8_t mode,skip,merge,affine,axis,hx,hy,maxX,maxY,reverse,rate,weight,zero,one,truth;
};
struct Region{uint16_t size[18],geo[20],spectrum[16];};
struct Node{uint32_t index;Region data;};
static_assert(sizeof(Node)==112&&sizeof(Point)==58);
using Shelf=std::array<uint8_t,48>;
inline int task(int c){
 if(c<25)return 0;
 if(c<28)return 1;
 if((c>=167&&c<175)||(c>=1296&&c<1299))return 2;
 if((c>=711&&c<833)||(c>=1125&&c<1203))return 3;
 if((c>=175&&c<179)||(c>=833&&c<837))return 4;
 if((c>=179&&c<269)||(c>=445&&c<535)||(c>=837&&c<927))return 5;
 if((c>=269&&c<445)||(c>=535&&c<711)||(c>=927&&c<1103))return 6;
 return -1;
}
constexpr int NF=128;
using Feature=std::array<int16_t,NF>;
inline int length(unsigned x){return x?32-__builtin_clz(x):0;}
inline int diff(int a,int b){return a&&b?a-b:-16;}
inline int count(int a){return __builtin_popcount(unsigned(a));}
struct Past{
 int votes[7]{},score[7]{},cost[7]{},age[7]{},total=0;
 int bin[7]{},good[7]{},spin[7]{},pre[7]{};
 int last=0,small=0,large=0,unit=0;
 void enter(){
   total=last=small=large=unit=0;
   for(int i=0;i<7;i++)bin[i]=good[i]=pre[i]=spin[i]=0;
 }
 void add(int g,int r,int y){
    int d=1024*y-2*r-1;
    votes[g]+=d-votes[g]/32;score[g]+=d-score[g]/512;
    cost[g]+=((r>255)?d:-d)-cost[g]/128;++age[g];
    total++;bin[g]++;good[g]+=y;spin[g]+=d;pre[g]=(2*pre[g]+y)&31;
    if(g==3){last+=y;}
    if(g==5){unit+=y;small+=1-y;}
    if(g==6){large+=y;}
 }
};
inline Feature describe(const Point&a,const Region&b,const Shelf&sp,const Past&p,int g) {
  const auto *s=b.size,*h=b.geo,*f=b.spectrum;
  const int w=s[2],l=s[3],d=w+l,W=s[10],H=s[11],X=s[12],Y=s[13];
  const int u=int(h[3]),v=int(h[2]);
  Feature z{};
  int c=a.c,r=a.r;
  z[0]=c;z[1]=r;z[2]=s[0];z[3]=s[1];z[4]=w;z[5]=l;z[6]=d;z[7]=w-l;z[8]=s[4];z[9]=s[5];z[10]=s[6];z[11]=s[7];z[12]=s[8];z[13]=s[9];z[14]=s[16];z[15]=s[17];z[16]=h[17];z[17]=s[14];z[18]=s[15];z[19]=a.inter;
  z[20]=diff(w,W);z[21]=diff(l,H);z[22]=diff(w,X);z[23]=diff(l,Y);
  z[24]=W?d-W-H:-16;z[25]=X?d-X-Y:-16;z[26]=2*d-W-H-X-Y;
  z[27]=diff(W,H);z[28]=diff(X,Y);z[29]=s[8]+8*s[7];z[30]=count(s[9]);z[31]=h[16];
  for(int j=0;j<16;j++)z[32+j]=h[j];
  for(int j=0;j<16;j++)z[48+j]=f[j];
  z[64]=u+v;z[65]=u-v;z[66]=f[6]+f[7];z[67]=f[6]-f[7];z[68]=f[12]+f[13];z[69]=h[10]+h[11];
  z[70]=f[4]+f[5]-2*d;z[71]=std::max(f[10],f[11]);
  z[72]=length(p.age[g]);z[73]=p.votes[g]/16;z[74]=p.score[g]/128;z[75]=p.cost[g]/64;
  z[76]=length(p.total);z[77]=length(p.bin[g]);z[78]=64*p.good[g]/(p.bin[g]+1);z[79]=p.pre[g];
  z[80]=std::clamp(p.spin[g]/8,-32000,32000);z[81]=p.last;z[82]=length(p.unit);z[83]=length(p.large);
  z[84]=64*p.large/(p.unit+1);z[85]=64*p.unit/(p.small+p.unit+1);
  z[86]=a.rate;z[87]=a.weight;
  if(g<3)return z;
  int a0=sp[0],b0=sp[1];
  z[88]=a.plane;z[89]=a0;z[90]=b0;z[91]=a0+b0;z[92]=a0-b0;z[93]=sp[8];z[94]=sp[9];z[95]=sp[10];
  z[96]=sp[12];z[97]=sp[13];z[98]=sp[14];z[99]=sp[3];
  if(g==3){
    int x=a.hx,y=a.hy,m=a.maxX,n=a.maxY;
    int i=a.axis==1?x:y;int hmax=a.axis==1?m:n;
    z[100]=a.axis;z[101]=x;z[102]=y;z[103]=m;z[104]=n;z[105]=a.reverse;
    z[106]=x+y;z[107]=x-y;z[108]=hmax-i;z[109]=m-x;z[110]=n-y;
    z[111]=m+n-x-y;z[112]=2*(x+y)-m-n;
    z[113]=x+y-sp[12];z[114]=x+y-sp[13];z[115]=sp[18];
    z[116]=2*(x+y)-f[6]-f[7];z[117]=x+y-f[10];z[118]=x+y-f[11];
    z[119]=2*(hmax-i)-hmax;z[120]=3*i-2*hmax;
    z[121]=i-sp[12];z[122]=i-sp[13];z[123]=i;
    z[124]=a0+b0-sp[12];z[125]=a0+b0-sp[13];z[126]=sp[6];z[127]=sp[11];
    return z;
  }
  int width=length(a.span);
  z[100]=width;z[101]=a0+b0-width;z[102]=a.groupIndex;
  if(g==4)return z;
  int x=a.x-1,y=a.y-1,k=a.kind,nz=a.nz-1,m=sp[34],o=count(sp[30]),B=sp[44];
  int site=a.position-1;
  z[103]=k;z[104]=a.state;z[105]=x;z[106]=y;z[107]=x+y;z[108]=x-y;
  z[109]=a.edge;z[110]=a.step;z[111]=nz;z[112]=m;z[113]=o;z[114]=m-o;
  z[115]=m-2*o;z[116]=m-3*o;z[117]=m-2*k;z[118]=a.span-a.position;
  z[119]=length(site);z[120]=64*a.position/(a.span+1);
  z[121]=sp[30];z[122]=sp[24]+sp[25];z[123]=sp[24]-sp[25];z[124]=sp[29];
  z[125]=std::min(std::max(B-7,0),8*(a.step-1)+1);
  z[126]=m>9?0:(5-o)*(9-m);
  z[127]=64*(nz+1)/(18-a.step);
  return z;
}
}
