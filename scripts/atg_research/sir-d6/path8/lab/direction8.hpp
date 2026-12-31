#pragma once
#include "pairs8.hpp"
#include "dynamics.hpp"
namespace variation{
using namespace split8;
constexpr int Branches=8,Cols=Choices+Branches;
struct Direction{
 U left=0,right=0,b1=0,b2=0;int8_t r[4]{};
 int sign(const int*v)const{
  return r[2*((v[left]>>b1)&1)+((v[right]>>b2)&1)];
 }
 inline int sign(const Atom&a,const Event&e)const{
  int l=get8(a,left,e),r0=left==right?l:get8(a,right,e);
  return r[2*((l>>b1)&1)+((r0>>b2)&1)];
 }
};
struct Pack{Direction d[Branches];};
struct Check{
 double z[Cols+1][Cols]{};
 void add(const int*x,double g,double h){
  for(int i=0;i<Cols;i++)if(x[i]){
   z[Cols][i]+=x[i]*g;
   double d=x[i]*h;auto*y=z[i];
   for(int j=0;j<=i;j++)y[j]+=x[j]*d;
  }
 }
};
struct Trial{
 vector<Pack>*v;vector<U>*layout;
 Check gram[Roles];
 Slow states[Roles][Choices][64]{},scalar[Roles][Branches]{};
 void reset(){
  for(int t=0;t<Roles;t++){
   fill_n(scalar[t],Branches,Slow{});
   for(int k=0;k<Choices;k++)fill_n(states[t][k],64,Slow{});
  }
 }
 void query(const Row&){}
 void charge(const Row&,const Event&,int){}
 void send(const Row&b){
  int t=b.tag;int data[Cols];
  for(int j=0;j<Choices;j++){
   int a=compact(j/2==21?0:b.value[j/2],layout->at(t*Choices+j));
   auto&x=states[t][j][a];data[j]=x.value();x.put(b.g,b.h);
  }
  for(int j=0;j<Branches;j++){
   auto&u=scalar[t][j];int x=v->at(t).d[j].sign(b.value);
   data[Choices+j]=fix3::roundi(x*u.value(),4);
   u.put(fix3::roundi(x*b.g,4),0);
  }
  gram[t].add(data,b.g/1024.,b.h/1048576.);
 }
};
}
