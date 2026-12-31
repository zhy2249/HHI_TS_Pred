#pragma once
#include "arc.hpp"
namespace a4x{
struct Scheme{
 uint16_t v[Tasks]{};
 constexpr Scheme(const Plan4&b){
  for(int t=0;t<Tasks;t++){
   auto&r=b.rule[t];int k=r.id;
   if(k>=0){
    int p=k==1?1:k==5?2:k==6?3:k==10?4:k==12?5:k==17?6:k==19?7:k==21?8:0;
    if(!p||r.off>127||r.shift<10||r.shift>13||r.layout>6||r.layout<0)throw 1;
    v[t]=uint16_t(p+16*r.layout+128*(r.shift-10)+(r.off<<9));
   }
  }
 }
};
constexpr Scheme plan128(Map128);
static_assert(sizeof(plan128)==98);
inline int locate(const Atom&v,unsigned p){
 switch(p&15){
  case 1:return v.key[1];
  case 2:return v.key[5];
  case 3:return v.key[6];
  case 4:return v.key[10];
  case 5:return v.id&63;
  case 6:return (v.key[1]&56)+(v.key[2]>>3);
  case 7:return (v.key[2]&56)+(v.key[8]&7);
  default:return 0;
 }
}
struct Aggregate{
 int16_t val[128]{};
 int16_t sum=0;
 int16_t at=-1;
 int8_t shift=0;
 uint8_t part=0;
 bool ongoing=false;
 void reset(){*this=Aggregate{};}
 inline int open(const Atom&a){
  int id=region(a);sum=0;
  if(id==48){
   int t=a.key[10];
   at=112+((t>>4)<<2)+((t>>1)&3);
   shift=pulse4(val[at],11);
  }else{
   unsigned p=plan128.v[id];at=-1;shift=0;
   if(p){
    unsigned layout=(p>>4)&7;
    at=(p>>9)+key4(locate(a,p),layout);
    shift=pulse4(val[at],10+((p>>7)&3));
   }
  }
  return shift;
 }
 inline void finish(int q,int y){
  if(at<0)return;
  sum+=innovation(q,y);
  ongoing=at>=112&&y&&part<7;
  if(!ongoing)val[at]=push4(val[at],sum);
 }
};
template<bool Lit>struct Walker: Online<Lit>{
 Aggregate hist;
 __m256i same{};
 using Online<Lit>::word;using Online<Lit>::role;using Online<Lit>::row;using Online<Lit>::state;
 using Online<Lit>::net;using Online<Lit>::bank;using Online<Lit>::feed;using Online<Lit>::last;
 void reset(){Online<Lit>::reset();hist.reset();same=_mm256_setzero_si256();}
 inline int tick(bool repeat){
  if(!repeat){
   same=net.expand(word.in(0));
   for(int i=1;i<5;i++)same=_mm256_add_epi16(same,net.expand(word.in(i)));
   for(int i=6;i<11;i++)same=_mm256_add_epi16(same,net.expand(word.in(i)));
  }
  auto b=_mm256_add_epi16(same,net.expand(word.in(5)));
  b=_mm256_add_epi16(b,net.expand(word.in(11)));feed=b;
  auto v=net.expand(baseRead+word.id);
  for(int i=1;i<4;i++)v=_mm256_add_epi16(v,net.expand(baseRead+word.out(i)));
  auto x=_mm256_add_epi16(b,_mm256_loadu_si256((const __m256i*)state.h));
  auto z=_mm256_madd_epi16(x,v);auto a=_mm_add_epi32(_mm256_extracti128_si256(z,1),_mm256_castsi256_si128(z));
  a=_mm_add_epi32(a,_mm_srli_si128(a,8));a=_mm_add_epi32(a,_mm_srli_si128(a,4));
  return clamp(int(rnd(_mm_cvtsi128_si32(a),14)),-48,48);
 }
 inline int query(const Event&e,const Side&z){
  role=e.role;bool repeat=hist.ongoing;
  if(repeat){
   assert(which(e)==1&&z.val[12]>0&&z.val[12]<=7);
   word.id=e.c;word.r=e.r;word.group=role;word.band=e.r>>4;
   int d=int(e.r)-e.u;word.grade=min(7,len(abs(d)))+8*(d<0);
   word.key[5]=e.extra.recency;word.key[11]=pack(z.val[7],z.val[12]);
  }else{
   word.set(e,z);if(word.pass())return row=512;
   hist.open(word);
  }
  hist.part=z.val[12];
  last=fix3::project(bank.target(role),role==37?512:e.u,word.r,tick(repeat));
  return row=code3(word.r,last.step+hist.shift);
 }
 inline void commit(int y){
  if(word.pass())return;
  hist.finish(row,y);
  fix3::observe(bank.target(role),last,row,y);
  net.write(state,word,feed,y);
 }
};
}
