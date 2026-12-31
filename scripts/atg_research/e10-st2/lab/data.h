#pragma once
#include "features.h"
#include "odds.h"
#include "family.h"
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
#include <numeric>
#include <chrono>
#include <cassert>
using namespace std;
using namespace st2;
static void ensure(bool ok,const string& message){if(!ok)throw runtime_error(message);}
struct Ev{
 int kind=0; // regular=0, ep=1, start=2, end=3
 unsigned c=0,r=0,g=0,y=0,n=0,active=0;
 Vector x{};
};
template<class Op>void parse(const string&path,Op fn){
 ifstream in(path,ios::ate|ios::binary);
 ensure(bool(in),"bad trace:"+path);
 size_t len=in.tellg();ensure(len>0&&len<(256u<<20),"trace size");
 vector<uint8_t> raw(len);in.seekg(0);in.read((char*)raw.data(),len);ensure(bool(in),"io");
 const auto *p=raw.data(),*e=p+len;
 unsigned last=0,tick=0;uint64_t hist=0;Snapshot s{};bool open=false;Ev ev;
 auto take=[&](void *a,int n){if(e-p<n)throw runtime_error("truncated");memcpy(a,p,n);p+=n;};
 while(p<e){
  unsigned k=*p++;
  if(k==255){if(open)throw runtime_error("start");hist=tick=last=0;s={};open=true;ev.kind=2;fn(ev);continue;}
  if(!open)throw runtime_error("not open");
  if(k==254){ev.kind=3;fn(ev);open=false;continue;}
  if(k==1){take(s.sp,sizeof s.sp);continue;}
  if(k==2){take(s.path,sizeof s.path);continue;}
  if(k==3){take(s.fr,sizeof s.fr);continue;}
  if(k>=64&&k<=96){ev.kind=1;ev.y=0;ev.n=k-64;take(&ev.y,(ev.n+7)/8);fn(ev);continue;}
  if(k!=0)throw runtime_error("opcode");
  uint16_t v[2];take(v,4);
  unsigned c=v[0]&2047,r=v[1],y=v[0]>>11;
  if(c>=1362||r>511||y>1)throw runtime_error("ctx");
  ev.kind=0;ev.c=c;ev.r=r;ev.y=y;ev.g=family[c];
  ev.active=materialise(ev.x,s,family,hist,last,tick,c,r,15);
  fn(ev);
  hist=(hist<<16)|(2+2*c+y);last=r;tick++;
 }
 ensure(!open,"unfinished");
}
inline int project(unsigned r,int d){return st1::oddsRow(r,clamp(d+194,0,384)>>2);}
struct Bank {
 int trees=0;
 vector<Node> nodes;
 void load(string path){
   ifstream in(path);int n;
   ensure(bool(in>>trees>>n)&&n>=0&&trees>=0&&trees<=Trees&&n<=Trees*64,"bad model "+path);
   nodes.resize(n);
   for(auto& v:nodes){int c,k,j;ensure(bool(in>>c>>k>>j)&&c>=0&&c<Bins&&k>=0&&k<=255&&j>=0&&j<=255,"node");v=Node{uint16_t(c),uint8_t(k),uint8_t(j)};}
   int t=0;
   for(int j=0;j<trees;j++){ensure(t<n&&nodes[t].jump>=4,"bad tree");t+=nodes[t].jump;}
   ensure(t==n,"invalid tree length");
 }
};
