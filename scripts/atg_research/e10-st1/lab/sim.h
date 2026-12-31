#pragma once
#include <algorithm>
#include <cstdint>
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>
#include <array>
#include <fstream>
#include <cstring>
#include <utility>
#include <stdexcept>
#include <iostream>
#include <iomanip>
#include <random>
#include "schema.h"
#include "odds.h"
#include "cal.h"
using namespace std;
using namespace st1;
struct Raw{unsigned v,lps;};
#include "writer.inc"
inline void ensure(bool ok,string msg){if(!ok)throw runtime_error(msg);}
struct Ev{
 int g=0,r=0,y=0,m=0;
 const uint8_t *bits=nullptr;
 bool enabled(unsigned h)const{return m&(1<<h);}
 int x(int i)const{return bits[i>>3]>>(i&7)&1;}
};
template<class Callback>void parse(const string& name, Callback consume){
 ifstream fs(name,ios::ate|ios::binary);ensure(fs.good(),"file "+name);
 size_t n=fs.tellg();vector<uint8_t> buf(n);fs.seekg(0);fs.read((char*)buf.data(),n);
 ensure(fs.good(),"read error");
 const uint8_t *p=buf.data(), *end=p+n;bool live=false;
 while(p<end){
  int k=*p++;
  if(k==255){ensure(!live,"begin");live=true;consume(Ev{k});continue;}
  ensure(live,"not open");
  if(k==254){consume(Ev{k});live=false;continue;}
  if(k>=64 && k<=96){
   unsigned x=0;int bytes=(k-64+7)/8;ensure(end-p>=bytes,"ep");memcpy(&x,p,bytes);p+=bytes;
   consume(Ev{k,int(x)}); continue;
  }
  ensure(k<20&&end-p>=4,"header");
  int v=p[0]+256*p[1],m=p[2]+256*p[3];p+=4;
  ensure(v<1024&&m<4096,"data");
  int b=(sizes[k]+7)>>3;ensure(end-p>=b,"bits");
  consume(Ev{k,v&511,v>>9,m,p});p+=b;
 }
 ensure(!live,"unfinished");
}
static constexpr double unit=0.69314718055994530942/64;
struct Table {
 int sz=0,ix[5]={},val[32]={};
 int address(const Ev&e)const{int x=0;for(int j=0;j<sz;j++)x|=e.x(ix[j])<<j;return x;}
};
inline unsigned request(int r,int d){return oddsRow(r,clamp(d+194,0,384)>>2);}
struct Learn {
 int id=0;
 vector<Table> trees[20];
 void read(int i,const string& home){
  id=i;
  if(id==12||!id)return;
  ifstream f(home+"/"+to_string(i)+".txt");
  for(int g=0;g<20;g++){
   int k,t; f>>k>>t;
   ensure(f.good()&&k==g&&t>=0&&t<=caps[g][1],"model table count");
   trees[g].resize(t);
   for(auto &a:trees[g]){
    f>>a.sz;ensure(a.sz>0&&a.sz<=5,"depth");
    for(int j=0;j<a.sz;j++){
      f>>a.ix[j];int v=a.ix[j];
      ensure(v>=0&&unsigned(v)<sizes[g]&&(tag[g][v]==id||(!tag[g][v]&&j>0)),"unapproved source");
    }
    for(int j=0;j<(1<<a.sz);j++){f>>a.val[j];ensure(f.good()&&abs(a.val[j])<=127,"weights");}
   }
  }
 }
};
struct Predictor {
 Moment state[6]{};
 int get(const Ev&e,const Learn&t,int budget,int &used){
  used=0;
  if(t.id==12){
    int slot=slots[e.g][1-(e.m&1)];
    if(slot<0)return e.r;
    auto&u=state[slot];int y=parallel(e.r,u.restore(0));u.observe(0,y,e.y);return y;
  }
  if(!e.enabled(t.id))return e.r;
  const auto& trees=t.trees[e.g];
  used=min({(int)trees.size(),caps[e.g][1-(e.m&1)],budget});
  int d=0;for(int i=0;i<used;i++)d+=trees[i].val[trees[i].address(e)];
  return request(e.r,d);
 }
};
