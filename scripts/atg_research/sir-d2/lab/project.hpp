#pragma once
#include "common.hpp"
struct Atom{int bias=0,m[4]{},w[64]{};};
Atom rule[20][32];
void base0(){
 init();ifstream f("meta/teacher.txt");int g,j;int n=0;
 while(f>>g>>j){
  auto&v=rule[g][j];f>>v.bias;for(auto&x:v.m)f>>x;for(auto&x:v.w)f>>x;assert(f);n++;
 }
 assert(n==354);
}
unsigned groupkey(const Cost&v,int g){
 unsigned k=0;
 for(int j=0;j<width[g];j++)if(v.a[j]!=255)k|=1u<<j;
 return k;
}
bool verify0(const Cost&v,int g){
 int s=0;
 for(int j=0;j<width[g];j++)if(v.a[j]!=255){
  const auto&t=rule[g][j];
  s+=t.bias+t.m[v.t]*t.w[v.a[j]];
 }
 return s==v.old;
}
int squeeze(int v,int m){
 int s=0,j=0;
 for(int i=0;i<6;i++)if(m>>i&1)s|=(v>>i&1)<<(j++);
 return s;
}
struct Cell{
 int mask=63;int8_t idx[256]{};double center=0;
 double val[64]{},info[64]{};
 Cell(){index(63);}
 void index(int q){
  mask=q;fill(idx,idx+256,-1);
  for(int i=0;i<64;i++)idx[i]=squeeze(i,q);
 }
 int size()const{return 1<<__builtin_popcount(mask);}
};
struct Model0{
 Cell a[20][32];
 void load(const string&file){
  ifstream f("models/"+file+".indexed");int g,j,mask,n=0;
  while(f>>g>>j>>mask){
   auto&r=a[g][j];r.index(mask);f>>r.center;
   for(int i=0;i<r.size();i++)f>>r.val[i];
   assert(f);n++;
  }
  assert(n==354);
 }
 int run(const Cost&z,int g,int&reads)const{
  int out=0;reads=0;
  for(int j=0;j<width[g];j++){
   const auto&c=a[g][j];int k=c.idx[z.a[j]];if(k<0)continue;
   const auto&t=rule[g][j];if(c.mask)reads++;
   out+=t.bias+t.m[z.t]*int(c.val[k]);
  }
  return out;
 }
};

