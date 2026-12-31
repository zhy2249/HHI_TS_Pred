#pragma once
#include "path.hpp"
namespace parity5{
using namespace marks;
constexpr int Dm=12;
struct Edge{
 unsigned mask;float unit;int type=0;
 void init(unsigned k,float v,int t){mask=k;unit=v;type=t;}
};
struct Place{
 int tag=0;
 int at=0,level=0;
};
struct Evidence{
 int x=0,m=0,mag=0,weight=0;
 void push(int a,int b){
  int w=min(2,abs(a))*min(2,abs(b)),s=sgn(a)*sgn(b);
  x+=s;m++;mag+=s*w;weight+=w*w;
 }
 float base()const{return x/(m+8.f);}
 float scaled()const{return mag/(weight+24.f);}
};
inline int lag(int a,int b){
 if(b<0||(!b&&a<0)){a=-a;b=-b;}
 if(b==0)return a==1?0:4;
 if(b==1)return a==0?1:a==1?2:a==-1?3:a==2?5:6;
 return 9+a;
}
inline int family(int d){return d<2?0:d<4?1:d==4||d==9?2:3;}
struct Candidates{
 static constexpr int Limit=896;
 Edge edge[Limit];int n=0;
 void reset(){n=0;}
 void push(unsigned mask,float s,int type){
  if(!s||!mask)return;
  assert(n<Limit);edge[n++].init(mask,s,type);
 }
};
struct History{
 Place coord[134][134]{};
 int prior=0;
 Evidence r[Dm]{};
 void get(const Code*a,int n,int low,Candidates&first,Candidates&weighted){
  int id=a->tu;
  if(prior!=id){prior=id;fill_n(r,Dm,Evidence{});}
  first.reset();weighted.reset();
  for(int i=0;i<n;i++){
   auto&c=a[i];int x=2+c.x(),y=2+c.y(),m=min(2,c.a());
   assert(c.tu==unsigned(prior));
   auto z=coord[y][x];assert(z.tag!=id);
   coord[y][x]={id,low+i,m};
  }
  for(int i=0;i<n;i++){
   auto&c=a[i];int x=2+c.x(),y=2+c.y(),amp=min(2,c.a()),h=0;
   float bias=0,mu=0,wide=0,longer=0;
   for(int j=-2;j<=2;j++)for(int v=-2;v<=2;v++)if(j||v){
    auto&t=coord[y+j][x+v];if(t.tag!=id||t.at>=low+i)continue;
    int k=lag(v,j);auto&u=r[k];
    int w=amp*min(2,abs(t.level));
    if(t.at>=low){
     unsigned mask=(1u<<i)|(1u<<(t.at-low));
     first.push(mask,u.base(),family(k));
     weighted.push(mask,u.scaled()*w,family(k));
    }else{
     int s=sgn(t.level);float b=u.base()*s,q=u.scaled()*s*w;
     if(k<4){bias+=b;mu+=q;h++;}else{wide+=b;longer+=q;}
    }
   }
   first.push(1u<<i,bias,4);weighted.push(1u<<i,mu,4);
   first.push(1u<<i,bias+.5f*wide,5);weighted.push(1u<<i,mu+.5f*longer,5);
   // Completed or within-word rectangles with longest side two.
   for(int dx=1;dx<=2;dx++)for(int dy=1;dy<=2;dy++)for(int sv:{-1,1})for(int sh:{-1,1}){
    auto&u=coord[y+sv*dy][x];auto&v=coord[y][x+sh*dx];auto&w=coord[y+sv*dy][x+sh*dx];
    if(u.tag!=id||v.tag!=id||w.tag!=id||max({u.at,v.at,w.at})>=low+i)continue;
    int sign=1,n0=0;unsigned mask=1u<<i;
    for(auto p:{u,v,w})if(p.at>=low)mask|=1u<<(p.at-low);else{sign*=sgn(p.level);n0++;}
    int kind=6+(dx+dy-2)+3*int(amp>1);
    first.push(mask,float(sign),kind);weighted.push(mask,float(sign),kind);
   }
  }
 }
 void commit(const Code*a,int n,int low){
  for(int i=0;i<n;i++){
   auto&c=a[i];int x=c.x()+2,y=c.y()+2,amp=min(2,c.a())*(1-2*c.sign());
   coord[y][x].level=amp;
   for(int j=-2;j<=2;j++)for(int v=-2;v<=2;v++)if(j||v){
    auto&t=coord[y+j][x+v];if(t.tag==prior&&t.at<low+i)r[lag(v,j)].push(t.level,amp);
   }
  }
 }
};
struct Basis{
 unsigned v[16]{};
 bool add(unsigned x){
  while(x){
   int i=__builtin_ctz(x);
   if(!v[i]){v[i]=x;return true;}
   x^=v[i];
  }
  return false;
 }
};
inline int type(const Code&c){return 4*c.inside()+2*c.inter()+int(c.w()+c.h()>=32);}
inline unsigned truth(const Code*a,int n){
 unsigned b=0;for(int i=0;i<n;i++)b+=unsigned(a[i].sign())<<i;return b;
}
struct Regression{
 int n=0;double g=0,h=0;float gain=0;
 void see(float s,int bin){
  s=clamp(s,-1.5f,1.5f);n++;g+=s*(.5-bin);h+=s*s*.25;
 }
 float pred(float s)const{return gain*clamp(s,-1.5f,1.5f);}
};
struct Fit{Regression f[2][8][12];};
}
