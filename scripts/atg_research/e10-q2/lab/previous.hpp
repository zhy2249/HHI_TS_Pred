#pragma once
#include <bits/stdc++.h>
#include "E10Probability.h"
#include "../metadata/q1_data.h"
using namespace std;
inline void req(bool cond,const string& s){if(!cond)throw runtime_error(s);}
using Face=array<double,64>;using Dir=array<int,4>;
constexpr double tick=.6931471805599453094/64;
constexpr int numTask[7]={0,0,3,3,3,4,3},budget[7]={0,0,30,22,18,8,70},firstatom[7]={0,0,4,7,10,13,17};
inline unsigned project(int raw,int d){return e10::oddsRow(raw,clamp(d+194,0,384)>>2);}
inline uint16_t fetch(const uint8_t*p){return uint16_t(p[0]+256*p[1]);}
struct Unit{
 int id=-1;Dir m{};int step=0,zero=0;array<int,64>q{};Face weight{},info{};
 int value(int a)const{return a==255?0:step*(q[a]-zero);}
 void save(ostream&f)const{f<<id;for(int k:m)f<<" "<<k;f<<" "<<step<<" "<<zero;for(int x:q)f<<" "<<x;f<<"\n";}
 void read(istream&f){
  f>>id;for(auto&k:m)f>>k;f>>step>>zero;for(auto&x:q)f>>x;
  req(bool(f)&&step>=1&&step<=16,"model data");
 }
};
struct Bank {
 int id=0,cap=0,bits=4;vector<Unit>units;
 void save(string path)const{ofstream f(path);f<<id<<" "<<cap<<" "<<bits<<" "<<units.size()<<"\n";for(auto&u:units)u.save(f);req(bool(f),"model output");}
 void read(string file){
  ifstream f(file);unsigned size=0;f>>id>>cap>>bits>>size;req(bool(f)&&id>=2&&id<=6&&size>0&&int(size)<=budget[id]&&cap>0&&cap<=int(size),"size "+file);
  units.resize(size);for(auto&u:units){u.read(f);req(u.id>=0&&u.id<W[id],"index");}
 }
 int run(const uint8_t*row,int&reads)const{
  int raw=fetch(row+2),tag=row[6],flags=row[7],d=0;
  int n=flags&2?cap:units.size();reads=0;
  for(int j=0;j<n;j++){
    const auto&u=units[j];int q=u.m[tag];
    if(!q||(!(flags&1)&&kind[id][u.id]==0))continue;
    d+=q*u.value(row[8+u.id]);++reads;
  }
  return project(raw,d);
 }
};
