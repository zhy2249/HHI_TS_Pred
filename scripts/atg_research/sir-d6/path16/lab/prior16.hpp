#pragma once
#include "trace.hpp"
#include "../../sir-d5/meta/family.h"
#define CM_TRAINER 1
#include "../../sir-d5/meta/E10Probability.h"
namespace prior16 {
constexpr int width[]={30,26,30,26,22,22,10,22,15,22,18,18,0,8,18,15,4,15,15,18};
constexpr int obtain[]={0,0,0,0,0,0,0,22,15,0,0,18,0,0,0,15,4,15,15,18};
inline int task(int g,int r){return g==1?r-1:g==10?r-10:g==13?r-13:g==6?r-20:g==14?r-24:0;}
struct Rule{int bias,m[4],w[64];};
struct Teacher{
 int start[21]={};
 Rule rows[354]{};
 void load(const string&path){
  for(int i=0;i<20;i++)start[i+1]=start[i]+width[i];
  assert(start[20]==354);
  ifstream f(path);int g,j,n=0;
  while(f>>g>>j){
   assert(start[g]+j==n);auto&z=rows[n++];f>>z.bias;
   for(auto&v:z.m)f>>v;
   for(auto&v:z.w)f>>v;
   assert(f);
  }
  assert(n==354);
 }
 inline int sum(int g,int sub,const U*a)const{
  int d=0;for(int i=0;i<width[g];i++){
   if(a[i]==255)continue;assert(a[i]<64);
   auto&v=rows[start[g]+i];d+=v.bias+v.m[sub]*v.w[a[i]];
  }
  return d;
 }
};
struct Fields{
 vector<U>v;size_t off=0;
 Fields(const string&name){
  ifstream f(name,ios::binary|ios::ate);assert(f);auto n=f.tellg();assert(n>=0);
  v.resize(size_t(n)+32);f.seekg(0);f.read((char*)v.data(),n);assert(f);
 }
 const U*read(int n){auto*p=v.data()+off;off+=n;assert(off<=v.size()-32);return p;}
 bool end()const{return off+32==v.size();}
};
struct Keys{
 Fields kept,extra;
 Keys(const string&src,const string&fresh):kept(src.substr(0,src.size()-5)+".extra"),extra(fresh+"/missing"){}
 const U*next(int g){return obtain[g]?extra.read(width[g]):kept.read(width[g]);}
 bool end()const{return kept.end()&&extra.end();}
};
inline int predict(int u,int s){return e10::oddsRow(u,clamp(s+194,0,384)>>2);}
}
