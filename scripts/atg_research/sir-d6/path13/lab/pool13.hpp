#pragma once
#include "probe13.hpp"
namespace pool13{
using namespace update13;
using namespace observation13;
struct Sample{
 Prior st;uint16_t c,u,m,v,b,q;int8_t tick,phase;uint8_t t,y;
};
static_assert(sizeof(Sample)==28);
struct Input13{
 int prev,frames=0,changed=0;
 int role[1362]{};
 template<class Fn>uint64_t apply(const Meta&m,Fn fn){
  pulse11::Large p;p.prepare(".");auto node=node5::readnode(node5::nnfile(m.id));Input x(m);Extra b(m);
  size_t ptr=0,n=0;uint64_t digest=0;auto v0=get7<Prior>(source(m.id),m.n);
  for(size_t j=0;j<x.n;j++){
   auto e=x[j];auto&z=b[j];int y=e.y;e.y^=1;
   if(z.flag&32){p.reset();std::fill_n(role,1362,-1);frames++;}
   if(ptr<node.size()&&j==node[ptr].at)p.begin(node[ptr++]);
   int q=p.query(e,z);digest=digest*11400714819323198485ULL+q;
   if(e.role!=37){
    auto&r=role[e.c];if(r>=0&&r!=e.role)changed++;
    bool first=r<0;r=e.role;auto&a=v0.at(n++);assert(a.row()==e.u);
    Sample s{a,e.c,e.u,e.r,uint16_t(p.row),uint16_t(p.record),uint16_t(q),int8_t(p.stage),int8_t(p.filter.shift),e.role,uint8_t(y)};
    fn(s,first);
   }
   p.commit(y);
  }
  assert(n==v0.size()&&ptr==node.size()&&frames==m.frames);
  return digest;
 }
};
constexpr int C13=48;
struct Dynamic{
 float g[3][8]{};
 int n=0,u0=0,previous=0,base0=0,priorValue=0,lastY=0,head=0;
 void read(const Sample&a,float*o){
  float u=prob4(a.u),m=prob4(a.m),v=prob4(a.v),b=prob4(a.b),q=prob4(a.q);
  float f=a.st.u0/32768.f,s=a.st.u1/32768.f,t=a.st.v0/32768.f,r=a.st.v1/32768.f;
  float norm=1.f/(.021f+u*(1.f-u));
  if(!n){u0=previous=a.u;head=a.m;}
  float z[]={1.f,prior[a.u]*.5f,(m-u)*norm,(v-m)*norm,(b-v)*norm,(q-b)*norm,a.tick/12.f,a.phase/6.f,
   (f-s)*norm,(t-f)*norm,(r-s)*norm,(s-u)*norm,(u-float(prob4(u0)))*norm,(u-float(prob4(previous)))*norm,
   n?lastY-(float)prob4(priorValue):0,n?lastY-(float)prob4(base0):0,
   (u-(float)prob4(u0))*(n<32)*norm,(f-s)*norm*(2*u-1),(t-f)*norm*(2*u-1),(r-s)*norm*(2*u-1),
   (q-u)*norm*abs((q-u)*norm),(u-(float)prob4(u0))*norm*abs((u-(float)prob4(u0))*norm),
   prior[a.u]*(n<8),float(n<8)};
  for(int i=0;i<24;i++)o[i]=cut(z[i]);
  float delta[]={a.y-q,m-u,v-m,b-v,q-b,u,q*(1-q),1.f};
  for(int i=0;i<3;i++){
   auto k=g[i];int base=24+i*8;
   float den=1.f/(k[6]+4.f);
   for(int j=0;j<5;j++)o[base+j]=den*k[j];
   o[base+5]=den*(k[7]*u-k[5]);
   o[base+6]=den*(k[7]*f-k[5]);
   o[base+7]=den*(k[7]*s-k[5]);
   int rate=i==0?a.st.rate>>4:i==1?a.st.rate&15:11;
   float alpha=1.f-ldexpf(1.f,-rate);
   for(int j=0;j<8;j++)k[j]=alpha*k[j]+delta[j];
  }
  n++;previous=a.u;base0=a.m;priorValue=a.q;lastY=a.y;
 }
};
struct Cov13{
 double g[C13]{},h[C13][C13]{},n=0;
 void add(const float*o,int y,int q){
  double p=prob4(q),r=y-p; n++;
  for(int i=0;i<C13;i++){
   double x=p*(1.-p)*o[i];g[i]+=r*o[i];
   #pragma omp simd
   for(int j=0;j<=i;j++)h[i][j]+=x*o[j];
  }
 }
};
}
