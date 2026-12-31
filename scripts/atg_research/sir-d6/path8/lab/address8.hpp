#pragma once
#include "invoice.hpp"
#include "../../sir-d5/meta/family.h"
namespace addr8{
using namespace path7;
constexpr int widths[21]={30,26,30,26,22,22,10,0,0,22,18,0,0,8,18,0,0,0,0,0,0};
constexpr int off[21]={0,30,56,86,112,134,156,0,0,166,188,0,0,206,214,0,0,0,0,0,0};
struct Rule{int bias,m[4],w[64];};
struct Tables{
 Rule code[20][31]{};
 Tables(){
  ifstream f("../sir-d5/meta/teacher.txt");int g,j,n=0;
  while(f>>g>>j){assert(g>=0&&g<20&&j>=0&&j<31);auto&r=code[g][j];f>>r.bias;for(int&u:r.m)f>>u;for(int&u:r.w)f>>u;assert(f);n++;}
  assert(n==354);
 }
};
struct Addresses{
 vector<U>mem;size_t k=0;
 explicit Addresses(const Meta&m){
  string name=m.file.substr(0,m.file.size()-5)+".extra";ifstream f(name,ios::binary|ios::ate);assert(f);
  mem.resize(f.tellg());f.seekg(0);f.read((char*)mem.data(),mem.size());assert(f);
 }
 int cols=0,n=0,shift=0,clipped=0;
 int value[30],index[30],slot[30];
 void read(const Tables&x,const Event&e){
  int g=e.role==37?20:st2::family[e.c];cols=widths[g];n=shift=clipped=0;
  if(!cols)return;
  int t=g==1?e.role-1:g==10?e.role-10:g==13?e.role-13:g==6?e.role-20:g==14?e.role-24:0;
  assert(t>=0&&t<4&&k+cols<=mem.size());
  for(int j=0;j<cols;j++){
   int a=mem[k++];if(a==255)continue;
   assert(a<64);auto&r=x.code[g][j];
   value[n]=r.bias+r.m[t]*r.w[a];index[n]=64*(off[g]+j)+a;slot[n]=j;
   shift+=value[n];n++;
  }
  int code=clamp(shift+194,0,384)>>2;
  assert(table0[e.u][code]==e.r);clipped=abs(shift)>192;
 }
 ~Addresses(){assert(k==mem.size());}
};
struct Summary{
 double age=0,g=0,curv=0;
 inline float fee(double alpha)const{return g/(curv+alpha);}
 void advance(float y,float p){age++;g+=y-p;curv+=p*(1-p);}
};
constexpr int P=56,G=37;
struct Sketch{
 Summary map[232*64]{},sub[232][2]{},prior[37]{};
 void clear(){*this=Sketch{};}
 void extract(float*v,const Addresses&a,const Event&e,int q){
  fill_n(v,P,0);int pos=0,neg=0,reused=0,binary=0;
  double d=a.shift*.010830424696249145;
  double ss=0,aa=0,ssign=0,ac=0,low=0,mid=0,high=0,raw=0,bip=0,tagged=0,balance=0,tie=0;
  for(int j=0;j<a.n;j++){
   int s=a.value[j],i=a.index[j];
   double t=s*.010830424696249145;
   auto&z=map[i];auto&u=sub[i>>6][s>=0];double g=z.fee(8.);
   pos+=s>0;neg+=s<0;reused+=z.age>0;binary+=z.age>8;
   aa+=abs(t);ss+=t*t;ssign+=t*abs(t);low+=z.fee(1.);mid+=g;high+=z.fee(64.);
   raw+=g*t;ac+=g*abs(t);bip+=u.fee(8.);tagged+=g*(s?1:0);
   balance+=g*(t<0?-1:1);tie+=((z.age>0)?g-prior[e.role].fee(32.):0);
   v[26+a.slot[j]]=t;
  }
  float y=::prior[q];
  double x[]={1.,y,d,y-d,d-(::prior[e.r]-::prior[e.u]),aa,ss,ssign,d*d-ss,aa*d,ss*d,double(a.n),double(pos-neg),double(pos+neg),
    double(reused),double(binary),low,mid,high,raw,ac,bip,tagged,balance,tie,double(prior[e.role].fee(32.))};
  static_assert(size(x)==26);
  for(int j=0;j<26;j++)v[j]=clamp(x[j],-32.,32.);
 }
 void observe(const Addresses&a,const Event&e,int q){
  float p=prob4(q);
  for(int j=0;j<a.n;j++){
   int s=a.value[j],i=a.index[j];
   map[i].advance(e.y,p);sub[i>>6][s>=0].advance(e.y,p);
  }
  prior[e.role].advance(e.y,p);
 }
};
struct Bank{
 double h[G][P+1][P]{};
 void add(const float*x,int tag,int y,int q){
  double u=prob4(q);auto&b=h[tag];
  for(int i=0;i<P;i++)if(x[i]){
   double d=x[i]*u*(1-u);b[P][i]+=x[i]*(y-u);
   for(int j=0;j<=i;j++)b[i][j]+=d*x[j];
  }
 }
};
constexpr int NM=10;
struct Predictor{float w[G][P]{};};
}
