#pragma once
#include "address8.hpp"
namespace relief {
using namespace addr8;
constexpr int M=52,N=49;
struct Lane{
 int n=0;int cell[M]{},idx[M]{};
 inline void set(const Addresses&a,const Event&e,const Side&s,int start){
  n=0;
  auto push=[&](int slot,int id){assert(id>=0&&id<64&&slot>=0&&slot<M);cell[n]=slot;idx[n]=id;n++;};
  for(int j=0;j<a.n;j++)push(a.slot[j],a.index[j]&63);
  Atom q{};q.set(e,s);
  if(q.pass())return;
  if(q.kind==1&&q.group!=31)q.key[11]=pack(start,s.val[12]);
  for(int j=0;j<12;j++)push(30+j,q.key[j]);
  push(42,q.id&63);push(43,q.band);push(44,q.grade);push(45,e.u/8);
  push(46,(q.key[2]&56)+(q.key[8]&7));
  push(47,(q.key[6]&56)+(q.key[7]&7));
  push(48,4*min(15,int(q.band))+min(3,int(q.grade)/4));
  push(49,8*(int(q.grade)&7)+(min(15,int(q.band))>>1));
  push(50,e.earlier);
  push(51,0);
 }
};
struct Phase{
 bool live=false;int start=0;
 void begin(const Event&e,const Side&s){
  if(!live&&which(e)>=0)start=e.role==31?min(6,int(e.r)/72):7;
  else if(live)assert(which(e)==1&&s.val[12]>0);
 }
 void end(const Event&e,const Side&s){live=which(e)>=0&&e.y&&s.val[12]<7;}
};
struct Mean{
 float g=0,h=0;
 inline float output()const{return clamp(g/(h+4.f),-2.f,2.f);}
 inline void put(float d,float w){g+=d;h+=w;}
};
struct Cache{
 Mean local[M][64];
 inline void extract(const Lane&l,float*x)const{
  for(int i=0;i<l.n;i++){int k=l.cell[i];x[k]=local[k][l.idx[i]].output();}
 }
 inline void push(const Lane&l,float d,float w){
  for(int i=0;i<l.n;i++)local[l.cell[i]][l.idx[i]].put(d,w);
 }
};
struct Cross{
 double mat[M+1][M]{};
 void add(const Lane&l,const float*x,double d,double p){
  for(int j=0;j<l.n;j++){
   int k=l.cell[j];double v=x[k];if(!v)continue;
   mat[M][k]+=d*v;
   auto*u=mat[k];double f=p*v;
   for(int h=0;h<j+1;h++){int z=l.cell[h];u[z]+=x[z]*f;}
  }
 }
};
struct Diagonal{
 Cross a[N];
};
struct Fit{
 float w[N][M];
};
constexpr int Options=14;
}
