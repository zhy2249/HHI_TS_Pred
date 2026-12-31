#pragma once
#include "rich_signals.hpp"
constexpr int groups=20;
constexpr int first[20]={0,30,56,86,112,134,292,302,156,171,324,193,-1,342,211,229,350,244,259,274};
constexpr int width[20]={30,26,30,26,22,22,10,22,15,22,18,18,0,8,18,15,4,15,15,18};
inline uint8_t sub(int c){return c<10?0:c<16?1:c<21?2:3;}

using byte0=unsigned char;
int slope0[354],ctr[354],cols[354],weights[354*64];
Table q4,q5,q6,q14;
using Rows=array<ofstream,20>;
int totals[20][4]{};
struct Block{
 int group=0,t=0,y=0,raw=0,shift=0,n=0;byte0 a[32]{};
 void push(int b,int v){assert(n<32&&(b<64||b==255));a[n++]=b;shift+=v;}
 void emit(Rows&streams){
  assert(n==width[group]&&t>=0&&t<4&&raw<512&&y<=1&&abs(shift)<30000);
  totals[group][t]++;
  uint16_t w=raw+512*y+1024*t;
  int16_t d=shift;auto&o=streams[group];o.write((char*)&w,2);o.write((char*)&d,2);o.write((char*)a,n);assert(o);
 }
 void fill1(const N1Row &z){
  int code=z.code&2047;raw=z.raw;y=z.code>>11;int role=sub(code);group=role>0;t=role?role-1:0;
  for(int i=first[group];i<first[group]+width[group];i++){
   const auto&r=priorN1[i];int m=role<2?r.m1:role==2?r.m2:r.m3;
   int b=z.adr[r.i];
   push(!m?255:b,b==255?0:m*r.x[b]);
  }
  assert(project(raw,shift)==priorScore(z,role));
 }
 void filln(const byte0*z,const Table&d,int g){
  group=g;t=z[6];raw=word(z+2);y=word(z)>>11;
  int flag=z[7],lim=flag&2?d.cap:d.n;
  for(int j=0;j<d.n;j++){
   bool work=j<lim&&d.active[j][t]&&(!d.pre[j]||(flag&1));int b=z[8+d.col[j]];
   push(work?b:255,work?d.score[j][t][b]:0);
  }
  int reads=0;assert(project(raw,shift)==d.row(z,raw,reads));
 }
 void fixed(int g,const byte0*adr,int used,bool indirect){
  group=g;
  for(int j=0;j<width[g];j++){
   int i=first[g]+j;
   if(j>=used){push(255,0);continue;}
   int key=adr[indirect?cols[i]:j];assert(key<64);push(key,slope0[i]*weights[64*i+key]-ctr[i]);
  }
 }
};
