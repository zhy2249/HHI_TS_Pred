#pragma once
#include "schema.h"
#include "maps.h"
#include <string>
#include <stdexcept>
#include <fstream>
namespace tq2{
using namespace std;
constexpr int width=32;
struct Gate{int f,first;vector<int16_t> cut;};
struct Bank{
 vector<Gate> tests;
 vector<array<int16_t,width>> weights;
 void load(const string &file){
   ifstream in(file);int d=0,n=0,m=0;in>>d>>n>>m;
   if(d!=width||n<1||n>128||m<=0||m>5000)throw runtime_error("bad model "+file);
   tests.resize(n);weights.resize(m);
   int base=0;
   for(auto& t:tests){
     int k;in>>t.f>>t.first>>k;
     if(t.f<0||t.f>=NF||k<0||k>255||base!=t.first)throw runtime_error("bad index");
     t.cut.resize(k);for(auto &v:t.cut)in>>v;
     if(!is_sorted(t.cut.begin(),t.cut.end()))throw runtime_error("cut order");
     base+=k+1;
   }
   for(auto&r:weights)for(auto&v:r)in>>v;
   if(!in||base!=m)throw runtime_error("truncated table");
 }
 int score(const Feature&x)const{
   int sum[width]={};
   for(auto&t:tests){
      auto bit=x[t.f];auto i=lower_bound(t.cut.begin(),t.cut.end(),bit)-t.cut.begin();
      auto &w=weights[i+t.first];
      for(int k=0;k<width;k++)sum[k]+=w[k];
   }
   int s=0;
   for(auto v:sum) s+=(v<0?-1:1)*int(H[min(512,(abs(v)+2)/4)]);
   return (s<0?-1:1)*((abs(s)+8)/16);
 }
};
struct Book{
 Bank b[7];
 void load(const string&stem,int epoch=10){
   for(int t=0;t<7;t++)b[t].load(stem+"/"+to_string(t)+"_"+to_string(epoch)+".tq");
 }
 static unsigned row(int raw,int s){
   uint64_t a=uint64_t(2*raw+1)*Exp[max(0,s)],b=uint64_t(1023-2*raw)*Exp[max(0,-s)];
   return unsigned((a<<9)/(a+b));
 }
};
}
