#pragma once
#include "label28.hpp"
#include "joint29.hpp"
#include "view35.hpp"
#include "sum35.hpp"
namespace special35{
using namespace quick28;
constexpr int cols=34;
struct Fields{
 int16_t feat[cols]{};
 void get(const Event&e,const Side&s,const test35::Run<4>&p){
  auto&a=p.memory;auto*t=s.val;
  _mm_storeu_si128((__m128i*)feat,a.current);
  _mm_storeu_si128((__m128i*)(feat+8),a.Z);
  _mm_storeu_si128((__m128i*)(feat+16),_mm_srai_epi16(a.field,3));
  feat[24]=(a.partial+32)>>6;
  feat[25]=t[14]*4;feat[26]=t[15]*16;
  feat[27]=std::min(31,int(t[2]+t[3]))*4;
  feat[28]=std::min(31,int(t[4]+t[5]))*4;
  feat[29]=t[7]*32;feat[30]=t[8]*8;feat[31]=t[6]*8;
 }
 void set(int u){feat[32]=(u>>1)-128;feat[33]=(feat[32]*feat[32])>>7;}
};
constexpr gradient35::Plan one{3,0};
struct Handle{
 test35::Run<4> p;
 gradient35::Learning d;
 Fields field;
 int row=0,primary=0,nxt=-1;
 void load(){p.weights.load("path35/work/P16e1.bin",59415038065638115ULL);p.settings=batch35::plans[16];}
 void reset(){p.reset();d=gradient35::Learning();nxt=-1;}
 int ask(const Event&e,const Side&s,int a,int b){
  p.amount=a;p.secondary=b;
  primary=p.query(e,s);row=primary;
  if(which(e)<0){assert(nxt<0);return row;}
  int k=p.k;assert(nxt<0?k<=1:nxt==k);
  if(k==1)field.get(e,s,p);
  field.set(e.u);
  row=d.prepare(one,k,p.memory.partial,e.u,p.memory.current,p.weights.rates);
  return row;
 }
 void update(const Event&e,int y){
  p.commit(y);
  if(which(e)>=0){d.post(one,p.k,y,row);nxt=!y||p.k==7?-1:p.k+1;}
 }
};
}
