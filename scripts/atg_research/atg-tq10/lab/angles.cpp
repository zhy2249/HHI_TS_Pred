// Numerical finite trellis. Independent of any bitstream, pixel I/O and codec.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <vector>
using namespace std;
constexpr double inf=1.e60;
struct Step{double v,r,d;int m,next;};
struct Path{double v,r,d;array<int,6>m;};
struct Angle {double c,s;};
inline Angle twist(int k) { double t=k/64.;return {(1-t*t)/(1+t*t),2*t/(1+t*t)}; }
inline double center(int n,double h){
 if(!n)return 0;
 double a=floor(n*h+.5),b=floor((n+1)*h+.5);
 return min(32767.,floor(a+(63/n)*(b-a)/1024.));
}
struct Job{
 const double *f,*h,*rates; int occupied,field,kind;
 double rho,trust;
 inline double fee(int s,int m,const double *r)const{
  if(kind==1)return m?2+2*floor(log2(m)):0;
  if(kind==2)return m?3+1.25*log2(m):0;
  if(kind==3)return m?1.5+.9*log2(m):0;
  return r[(s*80)*16+min(m,15)]+(m>15?2*log2(m/15.):0);
 }
 inline void visit(double x,int j,Path* val)const{
  Path q[4];for(auto &t:q)t.v=inf;
  const double *z=f+j*14;
  const double *r=rates+int(z[5])*16;
  double a=abs(x),D=h[0],w=h[1];
  int idx=int(z[3]);bool forced=occupied||z[9];int k=int(a/(2*D));
  for(int s=0;s<4;s++)if(val[s].v<inf/2){
   Step best[2]={{inf,0,0,0,0},{inf,0,0,0,0}};
   auto put=[&](int m){
    int a0=m&1, y=(s/2^a0)+2*(s%2),u=(int(z[6])%2)?y/2+2*(y%2):y;
    double err=a-center(m?2*m-(s&1):0,D);
    double r0=rho*(fee(s,m,r)+(kind?0:z[10+y]))+trust*(m!=idx);
    double dist=w*err*err,cost=r0+dist;
    if(cost<best[a0].v)best[a0]={cost,r0,dist,m,u};
   };
   if(!forced)put(0);
   // Style 4 restricts the amplitude to its observed value.
   if(kind==4)put(idx);
   else{
    for(int m=1;m<=min(3,k+4);m++)put(m);
    for(int m=max(4,k-3);m<=k+4;m++)put(m);
    if(idx>3&&(idx<k-3||idx>k+4))put(idx);
   }
   for(auto &b:best)if(b.v<inf/2){
    double sum=val[s].v+b.v;
    if(sum<q[b.next].v){
     q[b.next]=val[s];auto &u=q[b.next];u.v=sum;u.r+=b.r;u.d+=b.d;u.m[j]=(x<0?-1:1)*b.m;
    }
   }
  }
  for(int k0=0;k0<4;k0++)val[k0]=q[k0];
 }
 inline double source(const double*z) const { return field<3?z[field]:(.75*z[0]+.25*z[1]);}
 inline void pair(int low,int tick,Path*v)const{
  double x=source(f+low*14),y=source(f+(low+1)*14);
  Angle a=twist(tick);
  visit(-a.s*x+a.c*y,low+1,v);visit(a.c*x+a.s*y,low,v);
 }
 inline Path half(int signal,int tick,int endpoint)const{
  Path v[4]{};for(auto&t:v)t.v=inf;
  if(signal<0){
   v[int(h[3])].v=0;
   if(h[2]>4)pair(4,0,v);
   pair(2,tick,v);
   return v[endpoint];
  }
  v[signal].v=0;pair(0,tick,v);
  return *min_element(v,v+4,[](auto& a,auto& b){return a.v<b.v;});
 }
};
extern "C" void matrices(int N,const double*f,const double*h,const double*r,int occ,int fld,int kind,double rho,double trust,
                   int M,const int*ticks,double* table){
 for(int i=0;i<N;i++){
  Job b{f+i*84,h+i*14,r,occ,fld,kind,rho,trust};
  for(int k=0;k<M;k++){
   Path v[4]{};for(auto&t:v)t.v=inf;v[int(b.h[3])].v=0;
   if(b.h[2]>4)b.pair(4,0,v);
   b.pair(2,ticks[k],v);
   for(int s=0;s<4;s++){
    double *z=table+((i*M+k)*4+s)*2;
    z[0]=v[s].v;z[1]=b.half(s,ticks[k],0).v;
   }
  }
 }
}
extern "C" void path(int N,const double*f,const double*h,const double*r,int occ,int fld,int kind,double rho,double trust,
       const int*selector,double*out,int*labels){
 for(int i=0;i<N;i++){
  Job b{f+i*84,h+i*14,r,occ,fld,kind,rho,trust};
  const int*y=selector+i*3;
  auto a=b.half(-1,y[0],y[2]);auto z=b.half(y[2],y[1],0);
  for(int j=0;j<6;j++)labels[6*i+j]=(j<2?z:a).m[j];
  out[i*3]=a.v+z.v;out[i*3+1]=a.r+z.r;out[i*3+2]=a.d+z.d;
 }
}
