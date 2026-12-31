#pragma once
#include <bits/stdc++.h>
#include "E10Probability.h"
#include "../metadata/dict.h"
using namespace std;
inline void req(bool b,const string& msg){if(!b)throw runtime_error(msg);}
struct Wire{uint16_t code,raw,ref[3];uint8_t addr[82];};
static_assert(sizeof(Wire)==92);
inline int task(int id){return id<10?0:id<16?1:id<21?2:3;}
using Face=array<double,64>;
using Dir=array<int,3>;
constexpr double tick=.6931471805599453094/64;
inline unsigned project(int raw,int sum){return e10::oddsRow(raw,clamp(194+sum,0,384)>>2);}
struct Unit{
 int id=-1;Dir m{};int step=0,zero=0;array<int,64> q{};Face weight{},info{};
 int key(int t)const{return m[t? t-1:0];}
 int value(int a)const{return a==255?0:step*(q[a]-zero);}
 void save(ostream&f)const{f<<id;for(int d:m)f<<" "<<d;f<<" "<<step<<" "<<zero;for(int v:q)f<<" "<<v;f<<"\n";}
 void read(istream&f){
  f>>id;for(auto&k:m)f>>k;f>>step>>zero;
  req(id>=0&&id<144&&zero>=0&&zero<=15&&step>=1&&step<=16&&!(step&(step-1)),"bad model controls");
  for(auto&k:q){f>>k;req(k>=0&&k<16,"bad value");}
  req(bool(f),"short model");
 }
};
inline vector<Unit> load(const string&file){
 ifstream f(file);int n=0;f>>n;req(n>0&&n<=56,"invalid table count "+file);vector<Unit>r(n);
 for(auto&u:r)u.read(f);return r;
}
