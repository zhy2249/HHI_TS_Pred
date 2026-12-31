#pragma once
#include "path.hpp"
#include "observation.hpp"
#include "coarse.hpp"
#include "cluster.hpp"
namespace node5 {
struct Zbank {
 uint8_t exp[128]{};
 int8_t term[256][16]{};
 void make(const Vec*p){
  for(int i=0;i<256;i++){
   int e=0;
   for(int j=0;j<16;j++)while(e<7&&abs(p[i].z[j])*1024.f>127*(1<<e))e++;
   pairValue(exp,i,e);
   for(int j=0;j<16;j++)term[i][j]=int8_t(clamp(int(lroundf(1024.f*p[i].z[j]/(1<<e))),-127,127));
  }
 }
 inline __m256i get(int row)const{
  auto v=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)term[row]));
  return _mm256_sll_epi16(v,_mm_cvtsi32_si128(nibble(exp,row)));
 }
};
static_assert(sizeof(Zbank)==4224);
struct Inlet{
 int id;
 Zbank z{};
 void zero(){id=0;}
};
inline string name5(int index,int prec){return "path5/work/H"+to_string(index)+"_"+to_string(prec)+".dat";}
template<bool Lite,int Variant>struct Node: a4x::Walker<Lite>{
 using Ancestor=a4x::Walker<Lite>;
 using Ancestor::state;using Ancestor::feed;using Ancestor::net;using Ancestor::same;using Ancestor::word;
 using Ancestor::bank;using Ancestor::role;using Ancestor::row;using Ancestor::hist;using Ancestor::last;
 Zbank lift;
 __m256i z{},projected{};
 static constexpr bool supply=Variant==0||Variant==2||Variant==4||Variant==5;
 static constexpr bool widen=Variant==1||Variant==3;
 static constexpr bool warp=Variant==2||Variant==3||Variant==4;
 static constexpr bool reduce=Variant==4;
 unsigned int strength=4;
 void reset(){Ancestor::reset();z=projected=_mm256_setzero_si256();}
 void generate(){
  ifstream f("path5/work/H16_"+to_string(Variant)+"_6.bin",ios::binary);
  Model m(2);for(auto&v:m.x)f.read((char*)&v,sizeof(Vec));
  Vec term[96];for(auto&v:term)f.read((char*)&v,sizeof(Vec));
  Vec cells[256];for(auto&v:cells)f.read((char*)&v,sizeof(Vec));
  assert(f&&f.peek()==EOF);
  for(int j=baseRead;j<baseWrite;j++)for(auto&x:m.x[j].z)x*=1.f/.75f;
  IntModel q;q.make(m,Lite?4:8,4,true);net.weights.pack(q);
  for(int t=0;t<48;t++)for(int j=0;j<8;j++)for(int k=0;k<16;k++){
   float p=float(2*(j/2)+1)/8;
   float lam=1.f-term[t].z[k]-term[48+t].z[k]*(float(j%2)-p);
   int val=clamp(int(lround(4*lam)),-5,10)+5;
   pairValue(net.code,(8*t+j)*16+k,val);
  }
  lift.make(cells);
  ofstream w(name5(Variant,Lite?4:8),ios::binary);
  w.write((char*)&net.weights,sizeof(net.weights));w.write((char*)net.code,sizeof(net.code));w.write((char*)&lift,sizeof lift);w.close();assert(w);
 }
 void load(string dir,uint64_t guard=0){
  net.mode=4;string f=dir+"/H"+to_string(Variant)+"_"+to_string(Lite?4:8)+".dat";
  ifstream r(f,ios::binary);uint64_t hash=0;
  auto get=[&](void*p,size_t n){
   r.read((char*)p,n);if(!r)throw runtime_error("truncated node model");
   for(size_t i=0;i<n;i++)hash=hash*65599+((uint8_t*)p)[i];
  };
  get(&net.weights,sizeof net.weights);get(net.code,sizeof net.code);get(&lift,sizeof lift);
  if(r.peek()!=EOF||(guard&&hash!=guard))throw runtime_error("wrong node fingerprint");
  reset();
 }
 inline void begin(const Position&pos){
  z=projected=_mm256_setzero_si256();
  
  if(!pos.w)return;
  Hint v;v.build(pos);
  for(int j=0;j<inputs;j++)z=_mm256_add_epi16(z,lift.get(v.row(j)));
  if(strength!=4){
   auto scale=_mm256_set1_epi16(int(strength)*8192);
   z=_mm256_mulhrs_epi16(z,scale);
  }
  if constexpr(warp){
   auto w= _mm256_sign_epi16(z,_mm256_set1_epi32(-65535));
   projected=_mm256_mulhrs_epi16(w,_mm256_set1_epi16(1472));
  }
 }
 inline int encodeTick(bool repeat){
  if(!repeat){
   same=net.expand(word.in(0));
   for(int i=1;i<5;i++)same=_mm256_add_epi16(same,net.expand(word.in(i)));
   if constexpr(reduce){
    if(word.kind!=0)for(int i=6;i<=8;i++)same=_mm256_add_epi16(same,net.expand(word.in(i)));
   }else for(int i=6;i<=8;i++)same=_mm256_add_epi16(same,net.expand(word.in(i)));
   for(int i=9;i<11;i++)same=_mm256_add_epi16(same,net.expand(word.in(i)));
   if constexpr(supply)if(!word.kind)same=_mm256_add_epi16(same,z);
  }
  auto b=_mm256_add_epi16(same,net.expand(word.in(5)));
  feed=_mm256_add_epi16(b,net.expand(word.in(11)));
  auto x=_mm256_add_epi16(feed,_mm256_loadu_si256((const __m256i*)state.h));
  if constexpr(widen)if(!word.kind)x=_mm256_add_epi16(x,z);
  auto d=net.expand(baseRead+word.id);
  for(int j=1;j<4;j++)d=_mm256_add_epi16(d,net.expand(baseRead+word.out(j)));
  if constexpr(Variant==5)if(word.kind)x=_mm256_add_epi16(x,_mm256_mulhrs_epi16(z,_mm256_set1_epi16(16384)));
  if constexpr(warp)if(word.kind)d=_mm256_add_epi16(d,projected);
  auto u=_mm256_madd_epi16(x,d);auto a=_mm_add_epi32(_mm256_extracti128_si256(u,1),_mm256_castsi256_si128(u));
  a=_mm_add_epi32(a,_mm_srli_si128(a,8));a=_mm_add_epi32(a,_mm_srli_si128(a,4));
  return clamp(int(rnd(_mm_cvtsi128_si32(a),14)),-48,48);
 }
 inline int query(const Event&e,const Side&s){
  role=e.role;bool repeat=hist.ongoing;
  if(repeat){
   assert(which(e)==1&&s.val[12]&&s.val[12]<=7);
   word.id=e.c;word.r=e.r;word.group=role;word.band=e.r>>4;
   int d=int(e.r)-e.u;
   word.grade=min(7,len(abs(d)))+8*(d<0);
   word.key[5]=e.extra.recency;word.key[11]=pack(s.val[7],s.val[12]);
  }else{
   word.set(e,s);if(word.pass())return row=512;
   hist.open(word);
  }
  hist.part=s.val[12];
  last=fix3::project(bank.target(role),role==37?512:e.u,word.r,encodeTick(repeat));
  return row=code3(word.r,last.step+hist.shift);
 }
};
}
