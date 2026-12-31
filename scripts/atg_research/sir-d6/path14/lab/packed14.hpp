#pragma once
#include "sparse9.hpp"
#include "shared11.hpp"
#include "addr14.hpp"
namespace edge7 {
enum Flag14 { DropWrite=1,DropRead=2,DropOnline=4,DropBank=8,DropRoute=16,DropMean=32,DropSpace=64,DropFinal=128,Blank=256,DropWord=512,DropNode=1024,DropLate=2048,DropMove=4096 };
struct DirectSlot9 {
 int shift=0,part=0;
 bool ongoing=false,level=false;
 void reset(){ongoing=level=false;shift=part=0;}
 void open(const Atom&a){level=a.kind==1;shift=0;}
 void finish(int,int y){ongoing=level&&y&&part<7;}
};
template<bool Tiny,bool Pair,int Flags=0>struct PackedWeights:addr14::Map<((Flags>>16)&3)>{
 using M=addr14::Map<((Flags>>16)&3)>;
 U exp[baseWrite/2]{};
 U terms[M::nx*(Tiny?8:16)]{};
 U alphabet[Pair?32:16]{};
 U stateCode[(Pair?8:16)*M::nw]{};
 U code[48*8*8]{};
 node5::Zbank lift{};
 int8_t move[144][16]{};
 inline void read9(const string&file,uint64_t expected){
  ifstream in(file,ios::binary);in.read((char*)this,sizeof(*this));
  if(!in||in.peek()!=EOF)throw runtime_error("incorrect state file length");
  uint64_t key=0;
  for(size_t i=0;i<sizeof(*this);i++)key=key*65599+((const U*)this)[i];
  if(expected&&key!=expected)throw runtime_error("incorrect state fingerprint");
 }
 inline __m256i expand(int i)const{
  __m128i x;
  if constexpr(Tiny)x=_mm_sub_epi8(Instance<false>::get4(terms+8*i),_mm_set1_epi8(7));
  else x=_mm_loadu_si128((const __m128i*)(terms+16*M::coeff(i)));
  return _mm256_sll_epi16(_mm256_cvtepi8_epi16(x),_mm_cvtsi32_si128(nibble(exp,i)));
 }
 inline void write(State&s,const Atom&f,__m256i b,int y,int drive)const{
  int id=code6(f.id,y);
  assert(id>=0&&id<Keep&&(!y||!discard(f.id)));
  auto table=_mm_setr_epi8(0,2,4,8,16,32,64,-128,-64,-32,-16,-8,-4,-2,-1,0);
  __m128i tag,base;
  if constexpr(Pair){
   auto x=Instance<false>::get4(stateCode+id*8);
   tag=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)alphabet),x);
   base=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)(alphabet+16)),x);
  }else{
   auto x=_mm_loadu_si128((const __m128i*)(stateCode+M::write(id)*16));
   tag=_mm_and_si128(_mm_srli_epi16(x,4),_mm_set1_epi8(15));
   base=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)alphabet),_mm_and_si128(x,_mm_set1_epi8(15)));
  }
  auto coeff=_mm_shuffle_epi8(table,tag);
  auto a=_mm256_slli_epi16(_mm256_cvtepu8_epi16(coeff),7);
  int ix=keyRow(4,f,y);
  auto k=_mm256_cvtepi8_epi16(_mm_sub_epi8(Instance<false>::get4(code+8*ix),_mm_set1_epi8(5)));
  auto prod=_mm256_mullo_epi16(_mm256_min_epi16(_mm256_abs_epi16(b),_mm256_set1_epi16(6000)),_mm256_abs_epi16(k));
  auto val=_mm256_sign_epi16(_mm256_sign_epi16(_mm256_srli_epi16(_mm256_add_epi16(prod,_mm256_set1_epi16(2)),2),k),b);
  auto u=_mm256_sub_epi16(_mm256_slli_epi16(_mm256_cvtepi8_epi16(base),3),val);
  auto off=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)move[2*f.group+y]));
  auto term=_mm256_mullo_epi16(off,_mm256_set1_epi16(drive));
  auto bias=_mm256_sign_epi16(_mm256_srli_epi16(_mm256_add_epi16(_mm256_abs_epi16(term),_mm256_set1_epi16(4)),3),term);
  u=_mm256_add_epi16(u,bias);
  u=_mm256_max_epi16(_mm256_set1_epi16(-16128),_mm256_min_epi16(_mm256_set1_epi16(16128),u));
  auto diff=_mm256_sub_epi16(_mm256_loadu_si256((const __m256i*)s.h),u);
  auto prod0=_mm256_mulhrs_epi16(a,_mm256_abs_epi16(diff));
  _mm256_storeu_si256((__m256i*)s.h,_mm256_add_epi16(u,_mm256_sign_epi16(prod0,diff)));
 }
};
static_assert(sizeof(PackedWeights<false,false>)==94952);
static_assert(sizeof(PackedWeights<true,true>)==53064);
template<bool Tiny,bool Pair,bool KeepBank,int Flags>struct DirectEngine{
 PackedWeights<Tiny,Pair,Flags> net;
 int correction=0,stage=0;
 inline int value9(int)const{
  return clamp(((Flags&8192)?addr14::rd(355*stage,7):fix3::roundi(355*stage,7))+8*correction,-128,128);
 }
 Atom word{};
 int row=512;
 unsigned role=0;
 DirectSlot9 hist;
 struct Empty11{void reset(){}};
 std::conditional_t<KeepBank,fix3::Bank<38>,Empty11> bank;
 __m256i xx{},ss{};
 State state;
 __m256i z{},projected{},feed{},same{};
 fix3::Read last{};
 U reg=0;
 void reset(){
  word={};hist.reset();state.reset();bank.reset();role=0;row=512;reg=0;last={};
  z=projected=feed=same=_mm256_setzero_si256();
 }
 void begin(const node5::Position&s){
  z=projected=_mm256_setzero_si256();if(!s.w||(Flags&DropNode))return;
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
  if constexpr(Flags&DropWord)feed=_mm256_setzero_si256();
  auto x=_mm256_add_epi16(feed,_mm256_loadu_si256((const __m256i*)state.h));
  auto d=net.expand(baseRead+word.id);
  for(int i=1;i<4;i++)d=_mm256_add_epi16(d,net.expand(baseRead+word.out(i)));
  if(word.kind)d=_mm256_add_epi16(d,projected);
  correction=role==37?0:fix3::scaleof(word.r)-fix3::scaleof(e.u);
  auto v=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)net.move[96+word.group]));
  if constexpr(!(Flags&DropMove))d=_mm256_add_epi16(d,_mm256_mulhrs_epi16(_mm256_mullo_epi16(v,_mm256_set1_epi16(clamp(correction,-16,16))),_mm256_set1_epi16(2944)));
  if constexpr(Flags&DropRead)d=_mm256_setzero_si256();
  auto p=_mm256_madd_epi16(x,d);xx=x;ss=p;auto a=_mm_add_epi32(_mm256_extracti128_si256(p,1),_mm256_castsi256_si128(p));
  a=_mm_add_epi32(a,_mm_srli_si128(a,8));a=_mm_add_epi32(a,_mm_srli_si128(a,4));
  int tick=clamp(int(rnd(_mm_cvtsi128_si32(a),14)),-48,48);
  stage=tick;
  if constexpr(KeepBank)last=(Flags&8192)?addr14::project(bank.target(role),correction,tick):fix3::project(bank.target(role),role==37?512:e.u,word.r,tick);else last.step=tick;
  int act=(Flags&DropRoute)?0:filter.read(word,e,s,tag,repeat,last.step,advance);
  return row=code3(word.r,last.step+act+advance);
 }
 inline void commit(int y){
  if(word.pass())return;
  hist.finish(row,y);if constexpr(KeepBank){if constexpr(Flags&8192)addr14::observe(bank.target(role),last,row,y);else fix3::observe(bank.target(role),last,row,y);}
  if constexpr(!(Flags&DropWrite))if(!hist.ongoing)net.write(state,word,feed,y,value9(y));
 }
};
}

namespace edge7{
// Pay: 0 baseline, 1 terminal, 2 fused. Rule: 0 count, 1 absolute sum, 2 raw.
template<bool Tiny,bool KeepBank,int N,int B,int Flags>struct Forecast11: DirectEngine<Tiny,false,KeepBank,Flags>{
 using Base=DirectEngine<Tiny,false,KeepBank,Flags>;using Base::word;using Base::row;using Base::hist;
 sparse9::Direct filter;
 forecast11::Learner11<N,B> adapt;
 Map map;Storage edge;int16_t sums[1362]{};int t=0,record=0;int width=0;
 void reset(){
  adapt.reset();filter.reset();Base::reset();edge.reset(width);fill_n(sums,1362,0);
 }
 void boot(const string&root,uint64_t datahash=0,uint64_t edgehash=0,uint64_t pathhash=0){
  string tag=Tiny?"V2":"V8";
  if constexpr(((Flags>>16)&3)!=0)this->net.read9(root+"/path14/work/exact"+to_string((Flags>>16)&3)+".dat",datahash);
  else this->net.read9(root+"/path10/work/"+tag+".dat",datahash);map.load(root,edgehash);width=2048;filter.load(root,pathhash);reset();
 }
 void begin(const Spot&s){Base::begin(s);if constexpr(!(Flags&DropSpace))edge.begin<0>(s,map);}
 int query(const Event&e,const Side&s){
  t=e.role==37?37+epkind(s.line):e.role;
  int inc=(Flags&DropSpace||t==37||t==38)?0:edge.read(t,map);
  int q=Base::query8(e,s,inc,t,filter);
  int r=q;
  if(e.role!=37&&!(Flags&DropMean)){
   auto&v=sums[e.c];int w=v,k=min(q,511-q),cap=min(24,(k+3)>>2);
   {
    r=q-clamp((Flags&8192)?addr14::rd(w,9+max(0,7-len(k))):fix3::roundi(w,9+max(0,7-len(k))),-cap,cap);
    v=clamp(w+((Flags&8192)?addr14::rd((r-e.u)*1024-w,10):fix3::roundi((r-e.u)*1024-w,10)),-32767,32767);
   }
  }
  record=r;
  if(word.pass()||Flags&DropOnline)return r;
  return adapt.project(t,r,e.role==37?0:fix3::scaleof(e.u),Base::correction,Base::stage,filter.shift,Base::last.step-Base::stage,inc,Base::xx,Base::ss);
 }
 void commit(int y){
  Base::commit(y);
  if(!word.pass()){if constexpr(!(Flags&DropRoute))filter.write(row,record,y,hist.ongoing);if constexpr(!(Flags&DropOnline))adapt.observe(t,record,y);}
  if constexpr(!(Flags&DropSpace))edge.push<0>(t,record,y);
 }
};
}

