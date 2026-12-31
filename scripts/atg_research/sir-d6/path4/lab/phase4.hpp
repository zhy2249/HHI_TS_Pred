#pragma once
#include "base4.hpp"
namespace marks {
struct Code{
 uint32_t tu,w1,w2,w3;
 int x()const{return (w1>>1)&127;}
 int y()const{return (w1>>8)&127;}
 int w()const{return ((w1>>15)&127)+1;}
 int h()const{return ((w1>>22)&127)+1;}
 int a()const{return w2&65535;}
 int sign()const{return (w2>>16)&1;}
 int first()const{return !(w3&65535);}
 int inside()const{return w1&1;}
 int inter()const{return w1>>31;}
 int plane()const{return (w1>>29)&3;}
 int count()const{return int(w3>>16);}
 int position()const{return int(w3&65535);}
};
static_assert(sizeof(Code)==16);
inline vector<Code> load(const Meta&m){
 ostringstream w;w<<"path4/work/signs/"<<setw(3)<<setfill('0')<<m.id<<"/phase.bin";
 ifstream f(w.str(),ios::binary|ios::ate);assert(f);
 size_t d=f.tellg();assert(d%16==0&&d/16<=size_t(m.ep));f.seekg(0);
 vector<Code>z(d/16);if(d)f.read((char*)z.data(),d);assert(f);return z;
}
struct Known{
 int current=-1,state=0;
 int val[136][136]{};
 uint32_t id[136][136]{};
 void put(const Code&c){
  int x=c.x()+4,y=c.y()+4;assert(id[y][x]!=c.tu);
  val[y][x]=c.sign()?-c.a():c.a();id[y][x]=c.tu;
 }
 int fetch(const Code&c,int dx,int dy)const{
  int x=c.x()+dx+4,y=c.y()+dy+4;
  if(x<0||x>=136||y<0||y>=136)return 0;
  return id[y][x]==c.tu?val[y][x]:0;
 }
};
inline int sgn(int x){return (x>0)-(x<0);}
inline int shape(int x){return (x>1)+(x>3)+(x>10);}
}

