#pragma once
#include "route8.hpp"
namespace edge7 {
struct PlainPath {
 int shift=0,part=0;
 bool ongoing=false,level=false;
 void reset(){ongoing=level=false;shift=part=0;}
 void open(const Atom&a){level=a.kind==1;shift=0;}
 void finish(int,int y){ongoing=level&&y&&part<7;}
};
struct EngineBody8{
 Reduced net;
 Atom word{};
 int row=512;
 unsigned role=0;
 PlainPath hist;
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
 template<class Policy>inline int query8(const Event&e,const Side&s,int advance,int tag,Policy&filter){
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
  int act=filter.read(word,e,s,tag,repeat,last.step,advance);
  return row=code3(word.r,last.step+act+advance);
 }
 inline void commit(int y){
  if(word.pass())return;
  hist.finish(row,y);fix3::observe(bank.target(role),last,row,y);
  if(!hist.ongoing)net.write(state,word,feed,y);
 }
};
}

namespace edge7{
// Pay: 0 baseline, 1 terminal, 2 fused. Rule: 0 count, 1 absolute sum, 2 raw.
template<class Policy,bool Track=true>
struct Joined: EngineBody8{
 Policy filter;
 Map map;Storage edge;int16_t sums[1362]{};int t=0,record=0;int width=0;
 void reset(){
  filter.reset();EngineBody8::reset();edge.reset(width);fill_n(sums,1362,0);
 }
 void load(const string&root,int stride,uint64_t fold=0,uint64_t stamp=0){
  net.load(root+"/path6/work",fold);map.load(root,stamp);width=stride;reset();
 }
 void begin(const Spot&s){EngineBody8::begin(s);edge.begin<0>(s,map);}
 int query(const Event&e,const Side&s){
  t=e.role==37?37+epkind(s.line):e.role;
  int inc=(t==37||t==38)?0:edge.read(t,map);
  int q=EngineBody8::query8(e,s,inc,t,filter);
  int r=q;
  if(e.role!=37){
   auto&v=sums[e.c];int w=v,k=min(q,511-q),cap=min(24,(k+3)>>2);
   if(Track){
    r=q-clamp(fix3::roundi(w,9+max(0,7-len(k))),-cap,cap);
    v=clamp(w+fix3::roundi((r-e.u)*1024-w,10),-32767,32767);
   }
  }
  record=r;
  return r;
 }
 void commit(int y){
  EngineBody8::commit(y);
  if(!word.pass())filter.write(row,record,y,hist.ongoing);
  edge.push<0>(t,record,y);
 }
};
}
