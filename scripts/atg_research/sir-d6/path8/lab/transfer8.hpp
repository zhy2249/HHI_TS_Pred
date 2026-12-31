#pragma once
#include "links7.hpp"
namespace wave8{
using namespace path7;
constexpr int R=7,C=3,Fx=R*C;
struct Index{
 float v[Fx];
 int source;
 U x,y,w,h;
};
struct Codebook{
 alignas(64) float vec[8][128][128]{};
 Codebook(){
  for(int l=0;l<8;l++){
   int n=1<<l;
   for(int j=0;j<n;j++)for(int x=0;x<n;x++)
    vec[l][j][x]=float(j?sqrt(2.)*cos(M_PI*(x+.5)*j/n):1.);
  }
 }
 const float*at(int s,int n)const{assert(n>0&&!(n&(n-1))&&s<n);return vec[__builtin_ctz(n)][s];}
};
struct Line{
 int epoch=-1;int n=0;double energy=0;
 void begin(int id,float*f,int size){
  if(epoch==id)return;
  epoch=id;n=0;energy=0;fill_n(f,size,0);
 }
 void update(float z,float* __restrict f,const float* __restrict phi,int size,float* __restrict feat){
  float scale=1./sqrt(energy+1.);
  float a=fabs(z)*scale,normalize=1.f/sqrtf(float(size));
  float quad=0,m3=0,m4=0,thick=0,scale2=0,l1=0,rob=0;
  if(n){
   #pragma omp simd reduction(+:quad,m3,m4,thick,scale2,l1,rob)
   for(int i=0;i<size;i++){
    float base=f[i],x=base*scale,y=phi[i],p=x*y;
    float a2=x*x,b2=y*y;
    quad+=p;
    m3+=p*a2;
    m4+=p*b2;
    thick+=p/(.25f+a2);
    scale2+=p/(1.f+a2+a*a*b2);
    l1+=.5f*(fabsf(x+a*y)-fabsf(x-a*y));
    rob+=p/(.75f+fabsf(x));
    f[i]=base+z*y;
   }
  }else{
   for(int i=0;i<size;i++)f[i]=z*phi[i];
  }
  feat[0]=quad*normalize;
  feat[1]=-m3*normalize;
  feat[2]=-m4*normalize;
  feat[3]=thick*normalize;
  feat[4]=scale2*normalize;
  feat[5]=l1*normalize/(a+.01f);
  feat[6]=rob*normalize;
  n++;energy+=double(z)*z;
 }
};
struct Block{
 Line h[128],v[128],m;
 alignas(64) float row[128][128],col[128][128],image[16384],direction[16384];
 int step=0;double peak=0;uint64_t ops=0,solo=0;
 void take(const marks::Code&b,const Codebook&lut,int mode,Index&d){
  int w=b.w(),l=b.h(),x=b.x(),y=b.y(),id=b.tu;
  int lim=mode==0?1:mode==1?4:65535;
  float val=(b.sign()?-1.f:1.f)*min(b.a(),lim);
  auto*u=lut.at(x,w);auto*t=lut.at(y,l);
  h[y].begin(id,row[y],w);v[x].begin(id,col[x],l);m.begin(id,image,w*l);
  d.source=m.n;d.x=x;d.y=y;d.w=w;d.h=l;
  h[y].update(val,row[y],u,w,d.v);v[x].update(val,col[x],t,l,d.v+R);
  for(int iy=0;iy<l;iy++){
   float q=t[iy];float*out=direction+iy*w;
   #pragma omp simd
   for(int ix=0;ix<w;ix++)out[ix]=u[ix]*q;
  }
  m.update(val,image,direction,w*l,d.v+2*R);
  for(int k=0;k<3;k++)peak=max(peak,abs(double(d.v[k*R])));
  ops+=w*l;solo+=w+l;step++;
 }
};
inline int field(const marks::Code&b,const Index&d){
 return 16*b.inside()+8*b.inter()+4*int(b.plane()>0)+2*int(b.a()>1)+(d.w*d.h>=256);
}
inline const char*types[R]={"quadratic","cubic","harmonic","student","paired","absolute","soft"};
struct Point{
 float x[Fx];int g,t;int y,ep;
};
inline Point project(const marks::Code&b,const Index&d){
 Point p;for(int i=0;i<Fx;i++)p.x[i]=clamp(d.v[i],-6.f,6.f);
 p.g=field(b,d);p.y=b.sign();p.ep=b.inside();
 p.t=(p.g*4+min(3,logbin(d.source)/2))*2+int(2*min(b.w(),b.h())<max(b.w(),b.h()));
 return p;
}
constexpr int B=256;
struct Bank{
 struct Row{double g[Fx]{},h[Fx][Fx]{};int64_t n=0;};
 Row r[B]{};
 void add(const Point&p){
  auto&u=r[p.t];u.n++;
  for(int i=0;i<Fx;i++){
   if(!p.x[i])continue;
   u.g[i]+=p.x[i]*(p.y-.5);
   for(int j=0;j<=i;j++)u.h[i][j]+=.25*p.x[i]*p.x[j];
  }
 }
};
inline string file8(int i,int mode){return "path8/work/p"+to_string(i)+"_"+to_string(mode)+".stage";}
}
