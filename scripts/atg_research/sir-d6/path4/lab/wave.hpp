#pragma once
#include "base4.hpp"
struct Tone{
 uint16_t a,m,p;
 U x,y,w,h,j,bin,c,reset,act,extra;
 inline bool first()const{return j==0||act;}
 inline bool last()const{return j==7||!bin;}
 int col(int n)const{return min(n-1,(int(x)*n+w/2)/w);}
 int row(int n)const{return min(n-1,(int(y)*n+h/2)/h);}
};
static_assert(sizeof(Tone)==16);
inline string pathwave(const Meta&m){return "path4/work/wave_"+to_string(m.id)+".bin";}
inline vector<Tone> readwave(const Meta&m){
 ifstream f(pathwave(m),ios::binary|ios::ate);size_t n=f.tellg();
 assert(n%16==0&&n<=16*size_t(m.n));vector<Tone> z(n/16);f.seekg(0);f.read((char*)z.data(),n);assert(f);return z;
}
constexpr double Rscale=16./.693147180559945309;
struct Rstats{
 double ash=0,price0=0;
 double diff[4]{},delta[4]{},changed=0;
 int bins[4]{};
 void add(const Tone&t,int p,int post){
  int j=min(int(t.j),3),y=t.bin;
  double gain=price[p][y]-price[post][y];ash+=gain;price0+=price[p][y];
  diff[j]+=gain;delta[j]+=price[t.a][y]-price[post][y];bins[j]++;changed+=p!=post;
 }
 void put(ostream&w,int i,const string&name){
  w<<i<<','<<name<<','<<ash<<','<<price0<<','<<changed;for(int j=0;j<4;j++)w<<','<<diff[j]<<','<<delta[j]<<','<<bins[j];w<<'\n';
 }
};
const string fields4="i,label,gain,start,changed,bin0,all0,n0,bin1,all1,n1,bin2,all2,n2,bin3,all3,n3";
