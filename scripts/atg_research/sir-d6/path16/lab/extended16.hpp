#pragma once
#include "sparse9.hpp"
#include "shared11.hpp"
#include "addr14.hpp"
#include "lag12.hpp"
#include "priors12.hpp"
namespace edge7 {
struct DirectSlot15 {
 int shift=0,part=0;
 bool ongoing=false,level=false;
 void reset(){ongoing=level=false;shift=part=0;}
 void open(const Atom&a){level=a.kind==1;shift=0;}
 void finish(int,int y){ongoing=level&&y&&part<7;}
};
template<bool Lite>struct ArcRecord{
 static constexpr int stride=Lite?8:16;
 U read[stride];
 U prior[16];
 U write[2][16];
};
template<bool Lite>struct ArcData{
 uint16_t imap[1536]{};
 U input[916][Lite?8:16]{};
 uint16_t alias[1424]{};
 ArcRecord<Lite> records[Lite?384:512]{};
 U exp[48]{},rest[96][16]{},alphabet[16]{};
 U code[48*8*8]{};
 node5::Zbank lift{};
 int8_t move[144][16]{};
 inline void read9(const string&file,uint64_t expected){
  ifstream in(file,ios::binary);in.read((char*)this,sizeof(*this));
  if(!in||in.peek()!=EOF)throw runtime_error("incorrect state file length");
  uint64_t key=0;
  for(size_t i=0;i<sizeof(*this);i++)key=key*65599+((const U*)this)[i];
  for(int k:imap)if((k&1023)>=916||(k>>10)>8)throw runtime_error("bad input address");
  for(int k:alias)if((k&511)>=(Lite?384:512))throw runtime_error("bad joint address");
  if(expected&&key!=expected)throw runtime_error("incorrect state fingerprint");
 }
 static inline __m256i unpack(const U*ptr){
  if constexpr(Lite)return _mm256_cvtepi8_epi16(_mm_sub_epi8(Instance<false>::get4(ptr),_mm_set1_epi8(7)));
  return _mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)ptr));
 }
 inline __m256i expand(int i)const{
  int a=imap[i];
  auto x=unpack(input[a&1023]);
  if constexpr(Lite)return _mm256_sll_epi16(x,_mm_cvtsi32_si128(a>>10));
  return _mm256_slli_epi16(x,3);
 }
 inline __m256i extra(int i)const{
  auto x=_mm_loadu_si128((const __m128i*)rest[i]);
  return _mm256_sll_epi16(_mm256_cvtepi8_epi16(x),_mm_cvtsi32_si128(nibble(exp,i)));
 }
 inline void write(State&s,const Atom&f,__m256i b,int y,int drive,const ArcRecord<Lite>&record)const{
  auto table=_mm_setr_epi8(0,2,4,8,16,32,64,-128,-64,-32,-16,-8,-4,-2,-1,0);
  auto x=_mm_loadu_si128((const __m128i*)record.write[y]);
  auto tag=_mm_and_si128(_mm_srli_epi16(x,4),_mm_set1_epi8(15));
  auto base=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)alphabet),_mm_and_si128(x,_mm_set1_epi8(15)));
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
static_assert(sizeof(ArcData<false>)==64544);
static_assert(sizeof(ArcData<true>)==45952);
template<bool Lite>struct ArcCore{
 ArcData<Lite> net;
 int token=0,amount=0,kind=0,first=0,delta=0,fine=0,residue=0,rem=0,den=1;
 inline int unrounded(unsigned u,int t){
  int k=(t+194)>>2;
  if(k<0||k>96){
   int unit=k<0?-48:48;auto&pr=e10::oddsRatio[k-unit];
   uint64_t l=(2*u+1)*pr.num,r=(1023-2*u)*pr.den;
   if(k<0)r*=8;else l*=8;
   den=l+r;uint64_t num=l*512;
   int y=num/den;rem=2*int(num-y*den)-den;
   return y;
  }
  auto &v=e10::oddsRatio[k];int l=(2*u+1)*v.num;
  den=l+(1023-2*int(u))*v.den;
  int z=l*512;int y=z/den;
  rem=2*(z-y*den)-den;
  return y;
 }
 inline const ArcRecord<Lite>& slot()const{return net.records[token&511];}
 int correction=0,stage=0;
 inline int value9(int)const{
  return clamp(addr14::rd(355*stage,7)+8*correction,-128,128);
 }
 Atom word{};
 int row=512;
 unsigned role=0;
 DirectSlot15 hist;
 fix3::Bank<38> bank;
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
  token=net.alias[word.id];
  auto d=_mm256_sll_epi16(net.unpack(slot().read),_mm_cvtsi32_si128((token>>9)&15));
  for(int i=1;i<4;i++)d=_mm256_add_epi16(d,net.extra(word.out(i)-Events));
  if(word.kind)d=_mm256_add_epi16(d,projected);
  correction=role==37?0:fix3::scaleof(word.r)-fix3::scaleof(e.u);
  auto v=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)net.move[96+word.group]));
  d=_mm256_add_epi16(d,_mm256_mulhrs_epi16(_mm256_mullo_epi16(v,_mm256_set1_epi16(clamp(correction,-16,16))),_mm256_set1_epi16(2944)));
  auto p=_mm256_madd_epi16(x,d);xx=x;ss=p;auto a=_mm_add_epi32(_mm256_extracti128_si256(p,1),_mm256_castsi256_si128(p));
  a=_mm_add_epi32(a,_mm_srli_si128(a,8));a=_mm_add_epi32(a,_mm_srli_si128(a,4));
  int exact=_mm_cvtsi128_si32(a);int tick=clamp(int(rnd(exact,14)),-48,48);
  fine=clamp(exact,-48*16384,48*16384)-tick*16384;
  stage=tick;
  last=addr14::project(bank.target(role),correction,tick);
  int act=filter.read(word,e,s,tag,repeat,last.step,advance);
  int total=last.step+act+advance;
  delta=clamp(total,-48,48);residue=0;rem=0;den=1;
  int second=(kind&2)&&abs(total)<48?fine:0;
  if(role==37){
   residue=second;
   return row=code3(word.r,delta);
  }
  int f=(kind&1)?(amount-4*first)*4096:0;
  if(kind&4){
   int t=clamp((kind&1)?amount:4*first,-192,192)*4096+delta*16384+second;
   if(!(kind&64))t=clamp(t,-48*16384,48*16384);int step=(t+8192)>>14;residue=t-step*16384;
   if((kind&8)||std::abs(step)>48)return row=unrounded(e.u,4*step);
   return row=code3(e.u,step);
  }
  residue=second+f;
  return row=(kind&8)?unrounded(word.r,4*delta):code3(word.r,delta);
 }
 inline void commit(int y){
  if(word.pass())return;
  hist.finish(row,y);addr14::observe(bank.target(role),last,row,y);
  if(!hist.ongoing)net.write(state,word,feed,y,value9(y),slot());
 }
};
template<bool Lite>struct Arc:ArcCore<Lite>{
 using Base=ArcCore<Lite>;using Base::word;using Base::row;using Base::hist;
 sparse9::Direct filter;
 forecast11::Learner11<1,2> adapt;
 Map map;Storage edge;int16_t sums[1362]{};int t=0,record=0;int width=0;
 void baseReset(){
  adapt.reset();filter.reset();Base::reset();edge.reset(width);fill_n(sums,1362,0);
 }

 lagpulse::Model12<6,9> signedKernel;
 bool writing=false,ready=false;
 lagpulse::Input12 pending{};
 void prepare(const string&root,uint64_t check=0,uint64_t edgecheck=0,uint64_t path=0,uint64_t online=0){
  this->net.read9(root+(Lite?"/path15/work/Arc384.dat":"/path15/work/Arc512.dat"),check);
  map.load(root,edgecheck);width=2048;filter.load(root,path);
  adapt.load(root+"/path11/work/S00_8.dat",online);reset();
 }
 void enter(const Spot&s){Base::begin(s);}
 void begin(const Spot&s){enter(s);edge.begin<0>(s,map);}
 void reset(){
  baseReset();signedKernel.grid.age=0;std::memset(signedKernel.grid.row,0,sizeof signedKernel.grid.row);
  writing=ready=false;
 }
 void selectSlot(int x,int y,int mag,int type,bool first){
  if(first)signedKernel.reset();
  if(ready||x<0||x>=128||y<0||y>=128||mag<1||type<0||type>3)throw std::runtime_error("illegal direct sign metadata");
  pending={uint8_t(x),uint8_t(y),uint8_t(std::min(mag,2)),uint8_t(type)};ready=true;
 }
 inline int project(int q,int original,int inc){
  using namespace forecast11;
  int k=Base::stage;
  auto a=_mm_setr_epi16(32,original*2,Base::correction*8,(8*k+(k>0)-(k<0))/3,16*filter.shift/3,8*(Base::last.step-k),inc*8,0);
  auto b=_mm256_srai_epi32(_mm256_add_epi32(Base::ss,_mm256_set1_epi32(512)),10);
  auto c=_mm_packs_epi32(_mm256_castsi256_si128(b),_mm256_extracti128_si256(b,1));
  auto v=clamp96(_mm256_inserti128_si256(_mm256_castsi128_si256(a),c,1));
  auto h=clamp96(_mm256_srai_epi16(_mm256_add_epi16(Base::xx,_mm256_set1_epi16(8)),4));
  auto query=forecast11::Learner11<1,2>::choose(v,h,adapt.masks[t]);
  adapt.slots[0]=query;
  auto w=_mm256_madd_epi16(query,adapt.state[t][0].beta.load());
  auto X=_mm256_blend_epi32(v,query,0xf0);
  X=_mm256_insert_epi16(X,clamp(8*(q-row),-96,96),7);
  auto table=_mm_loadu_si128((const __m128i*)Base::slot().prior);
  auto coeff=[](__m128i x){return _mm256_cvtepi8_epi16(_mm_sub_epi8(_mm_and_si128(x,_mm_set1_epi8(15)),_mm_set1_epi8(7)));};
  auto add=_mm256_add_epi32(_mm256_madd_epi16(X,coeff(table)),_mm256_madd_epi16(h,coeff(_mm_srli_epi16(table,4))));
  int sum=sum11(_mm256_add_epi32(w,_mm256_sll_epi32(add,_mm_cvtsi32_si128(6+(Base::token>>13)))));
  int step=clamp(up11(sum,8)+((Base::residue+32)>>6),-4096,4096);
  if(q==512||!(Base::kind&8))return project11(q,step);
  int p0=2*q+1,scale=(p0*(1024-p0)+8)>>4;
  int off=int(int64_t(Base::rem)*(1<<23)/Base::den);
  return clamp(q+up11(up11(step*355,4)*scale+off,24),0,511);
 }
 int query(const Event&e,const Side&s){
  Base::amount=clamp(Base::amount,-192,192);Base::first=(Base::amount+2)>>2;
  t=e.role==37?37+epkind(s.line):e.role;
  int inc=(t==37||t==38)?0:edge.read(t,map);
  int q=Base::query8(e,s,inc,t,filter);
  int r=q;
  if(e.role!=37){
   auto&v=sums[e.c];int w=v,k=min(q,511-q),cap=min(24,(k+3)>>2);
   {
    r=q-clamp(addr14::rd(w,9+max(0,7-len(k))),-cap,cap);
    v=clamp(w+addr14::rd((r-e.u)*1024-w,10),-32767,32767);
   }
  }
  record=r;
  writing=word.pass();
  if(!writing)return project(r,e.role==37?0:fix3::scaleof(e.u),inc);
  if(!ready||r!=512)throw std::runtime_error("missing position for a direct sign");
  ready=false;
  return signedKernel.predict(pending,lagpulse::prior6);
 }
 inline void commit(int y){
  Base::commit(y);
  if(!writing){filter.write(row,record,y,hist.ongoing);adapt.observe(t,record,y);}
  edge.push<0>(t,record,y);
  if(writing)signedKernel.commit(y);
 }
};
using Large15=Arc<false>;
using Small15=Arc<true>;
}
