#pragma once
#include "events.hpp"
namespace d6{
constexpr int Drop=666,Keep=2*Events-Drop;
inline constexpr bool discard(int u){
 return (u>=179&&u<401)||(u>=445&&u<667)||(u>=837&&u<1059);
}
inline constexpr int cut6(int u){
 return std::clamp(u-179,0,222)+std::clamp(u-445,0,222)+std::clamp(u-837,0,222);
}
inline constexpr int code6(int id,int y){return 2*id+y-cut6(id);}
static_assert(code6(Events,0)==Keep);
struct Reduced{
 U alpha[8*Keep]{};
 U exp[baseWrite/2]{};
 U terms[(baseWrite+Keep)*16]{};
 U code[48*8*8]{};
 node5::Zbank lift;
 void load(const string&dir,uint64_t expected){
  ifstream f(dir+"/Fold16.bin",ios::binary);f.read((char*)this,sizeof(*this));
  if(!f||f.peek()!=EOF)throw runtime_error("invalid fold bank length");
  uint64_t h=0;for(size_t k=0;k<sizeof(*this);k++)h=h*65599+reinterpret_cast<U*>(this)[k];
  if(expected&&h!=expected)throw runtime_error("wrong compact coefficients");
 }
 inline __m256i raw(int k)const{return _mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)(terms+16*k)));}
 inline __m256i expand(int k)const{return _mm256_sll_epi16(raw(k),_mm_cvtsi32_si128(nibble(exp,k)));}
 inline void write(State&s,const Atom&f,__m256i b,int y)const{
  int id=code6(f.id,y);
  assert(id>=0&&id<Keep&&(!y||!discard(f.id)));
  auto table=_mm_setr_epi8(0,2,4,8,16,32,64,-128,-64,-32,-16,-8,-4,-2,-1,0);
  auto coeff=_mm_shuffle_epi8(table,Instance<false>::get4(alpha+id*8));
  auto a=_mm256_slli_epi16(_mm256_cvtepu8_epi16(coeff),7);
  int ix=keyRow(4,f,y);
  auto k=_mm256_cvtepi8_epi16(_mm_sub_epi8(Instance<false>::get4(code+8*ix),_mm_set1_epi8(5)));
  auto prod=_mm256_mullo_epi16(_mm256_min_epi16(_mm256_abs_epi16(b),_mm256_set1_epi16(6000)),_mm256_abs_epi16(k));
  auto val=_mm256_sign_epi16(_mm256_sign_epi16(_mm256_srli_epi16(_mm256_add_epi16(prod,_mm256_set1_epi16(2)),2),k),b);
  auto u=_mm256_sub_epi16(_mm256_slli_epi16(raw(baseWrite+id),3),val);
  auto diff=_mm256_sub_epi16(_mm256_loadu_si256((const __m256i*)s.h),u);
  auto prod0=_mm256_mulhrs_epi16(a,_mm256_abs_epi16(diff));
  _mm256_storeu_si256((__m256i*)s.h,_mm256_add_epi16(u,_mm256_sign_epi16(prod0,diff)));
 }
};
static_assert(sizeof(Reduced)==126072-24*Drop);
struct FoldBody{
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
 inline int query(const Event&e,const Side&s){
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
  return row=code3(word.r,last.step+hist.shift);
 }
 inline void commit(int y){
  if(word.pass())return;
  hist.finish(row,y);fix3::observe(bank.target(role),last,row,y);
  if(!hist.ongoing)net.write(state,word,feed,y);
 }
};
struct DriftBody:node5::Node<false,2>{};
template<bool Fold>struct Forecast:conditional_t<Fold,FoldBody,DriftBody>{
 using Base=conditional_t<Fold,FoldBody,DriftBody>;
 int16_t sum[1362]{};
 void reset(){Base::reset();fill_n(sum,1362,0);}
 void load(const string&root,uint64_t check=0){
  if constexpr(Fold)this->net.load(root+"/path6/work",check);
  else{this->strength=3;Base::load(root+"/path5/work",check);}
  reset();
 }
 inline int query(const Event&e,const Side&s){
  int q=Base::query(e,s);
  if(e.role==37)return q;
  int c=e.c,w=sum[c],dist=min(q,511-q);
  int shift=9+max(0,7-len(dist)),limit=min(24,(dist+3)>>2);
  int next=q-clamp(fix3::roundi(w,shift),-limit,limit);
  int diff=(next-int(e.u))*1024-w;
  sum[c]=int16_t(clamp(w+fix3::roundi(diff,10),-32767,32767));
  return next;
 }
};
}
