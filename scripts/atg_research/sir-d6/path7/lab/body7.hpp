#pragma once
#include "engine7.hpp"
namespace edge7 {
struct Body{
 Reduced net;
 Atom word{};
 int row=512;
 unsigned role=0;
 a4x::Aggregate hist;
 fix3::Bank<38> bank;
 State state;
 __m256i z{},projected{},feed{},same{};
 fix3::Read last{};
 U reg=0;
 void reset(){
  word={};hist.reset();state.reset();bank.reset();role=0;row=512;reg=0;last={};
  z=projected=feed=same=_mm256_setzero_si256();
 }
 void begin(const node5::Position&s){
  z=projected=_mm256_setzero_si256();if(!s.w)return;
  node5::Hint v;v.build(s);
  for(int j=0;j<node5::inputs;j++)z=_mm256_add_epi16(z,net.lift.get(v.row(j)));
  z=_mm256_mulhrs_epi16(z,_mm256_set1_epi16(24576));
  projected=_mm256_mulhrs_epi16(_mm256_sign_epi16(z,_mm256_set1_epi32(-65535)),_mm256_set1_epi16(1472));
 }
 inline int query(const Event&e,const Side&s,int advance){
  role=e.role;bool repeat=hist.ongoing;
  if(repeat){
   assert(which(e)==1&&s.val[12]>0&&s.val[12]<=7);
   word.id=e.c;word.r=e.r;word.group=role;word.band=e.r>>4;
   int d=int(e.r)-e.u;word.grade=min(7,len(abs(d)))+8*(d<0);
   word.key[5]=e.extra.recency;word.key[11]=pack(reg,s.val[12]);
  }else{
   word.set(e,s);if(word.pass())return row=512;
   hist.open(word);
   if(word.kind==1){
    reg=role==31?min(6,int(e.r)/72):7;
    if(role!=31)word.key[11]=pack(reg,s.val[12]);
   }
   same=net.expand(word.in(0));
   for(int i=1;i<5;i++)same=_mm256_add_epi16(same,net.expand(word.in(i)));
   for(int i=6;i<11;i++)same=_mm256_add_epi16(same,net.expand(word.in(i)));
   if(!word.kind)same=_mm256_add_epi16(same,z);
  }
  hist.part=s.val[12];
  auto b=_mm256_add_epi16(same,net.expand(word.in(5)));
  feed=_mm256_add_epi16(b,net.expand(word.in(11)));
  auto x=_mm256_add_epi16(feed,_mm256_loadu_si256((const __m256i*)state.h));
  auto d=net.expand(baseRead+word.id);
  for(int i=1;i<4;i++)d=_mm256_add_epi16(d,net.expand(baseRead+word.out(i)));
  if(word.kind)d=_mm256_add_epi16(d,projected);
  auto p=_mm256_madd_epi16(x,d);auto a=_mm_add_epi32(_mm256_extracti128_si256(p,1),_mm256_castsi256_si128(p));
  a=_mm_add_epi32(a,_mm_srli_si128(a,8));a=_mm_add_epi32(a,_mm_srli_si128(a,4));
  int tick=clamp(int(rnd(_mm_cvtsi128_si32(a),14)),-48,48);
  last=fix3::project(bank.target(role),role==37?512:e.u,word.r,tick);
  return row=code3(word.r,last.step+hist.shift+advance);
 }
 inline void commit(int y){
  if(word.pass())return;
  hist.finish(row,y);fix3::observe(bank.target(role),last,row,y);
  if(!hist.ongoing)net.write(state,word,feed,y);
 }
};
}
