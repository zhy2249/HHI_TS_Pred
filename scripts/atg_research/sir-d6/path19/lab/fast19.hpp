#pragma once
#include "bank18.hpp"
#include "gate18.hpp"
#include "path18.hpp"
namespace path19{
using namespace direct18;
struct DirectSlot15 {
 int shift=0,part=0;
 bool ongoing=false,level=false;
 void reset(){ongoing=level=false;shift=part=0;}
 void open(const Atom&a){level=a.kind==1;shift=0;}
 void finish(int,int y){ongoing=level&&y&&part<7;}
};
template<bool Fine,int Speed>struct ArcCore{
 bool thin=false;
 U masks[49]{};
 bool upper=false;
 void switches(int i){std::ifstream in("path19/work/rules.dat",ios::binary);in.seekg(49*i);in.read((char*)masks,49);assert(in&&masks[37]==0);}

 Data18<Fine> net;
 int token=0,amount=0,residue=0;
 static inline int mergeRow(int u,int step){
  if(abs(step)<=48)return code3(u,step);
  int sign=step<0;
  const auto&a=e10::oddsRatio[sign?step+96:step];
  unsigned v=(2*u+1)*a.num,w=(1023-2*u)*a.den;
  if(sign)w*=8;else v*=8;
  return int((uint64_t(v)<<9)/(v+w));
 }
 inline const Atom18& slot()const{return net.records[token&511];}
 int correction=0,stage=0;
 inline int value9(int)const{
  return clamp(addr14::rd(355*stage,7)+8*correction,-128,128);
 }
 Atom word{};
 int row=512;
 unsigned role=0;
 DirectSlot15 hist;

 __m256i xx{},ss{};
 State state;
 __m256i z{},projected{},feed{},same{};

 U reg=0;
 void reset(){
  word={};hist.reset();state.reset();role=0;row=512;reg=0;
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
  if(thin){
   stage=0;correction=fix3::scaleof(word.r)-fix3::scaleof(e.u);
   token=net.alias[word.id];filter.read(word,e,s,tag,false,0,0);
   return row=e.r;
  }
  auto x=_mm256_add_epi16(feed,_mm256_loadu_si256((const __m256i*)state.h));
  token=net.alias[word.id];
  auto d=_mm256_sll_epi16(decoded(slot().read),_mm_cvtsi32_si128((token>>9)&15));
  for(int i=1;i<4;i++)d=_mm256_add_epi16(d,net.extra(word.out(i)-Events));
  if(word.kind)d=_mm256_add_epi16(d,projected);
  correction=role==37?0:fix3::scaleof(word.r)-fix3::scaleof(e.u);
  auto v=net.move(96+word.group);
  d=_mm256_add_epi16(d,_mm256_mulhrs_epi16(_mm256_mullo_epi16(v,_mm256_set1_epi16(clamp(correction,-16,16))),_mm256_set1_epi16(2944)));
  auto p=_mm256_madd_epi16(x,d);xx=x;ss=p;auto a=_mm_add_epi32(_mm256_extracti128_si256(p,1),_mm256_castsi256_si128(p));
  a=_mm_add_epi32(a,_mm_srli_si128(a,8));a=_mm_add_epi32(a,_mm_srli_si128(a,4));
  int exact=_mm_cvtsi128_si32(a);int tick=clamp(int(rnd(exact,14)),-48,48);
  int fine=clamp(exact,-48*16384,48*16384)-tick*16384;
  stage=tick;
  int act=filter.read(word,e,s,tag,repeat,tick,advance);
  int total=tick+act+advance;
  int tail=abs(total)<48?fine:0,delta=clamp(total,-48,48);
  if(role==37){residue=tail;return row=code3(word.r,delta);}
  int z0=amount*4096+delta*16384+tail;
  int nearest=(z0+8192)>>14;residue=z0-nearest*16384;
  return row=mergeRow(e.u,nearest);
 }
 inline void commit(int y){
  if(word.pass())return;
  hist.finish(row,y);
  if(!hist.ongoing)net.template write<Speed>(state,word,feed,y,value9(y),token&511);
 }
};
template<bool Fine,int Speed,bool Mean=true,bool Edge=false,bool Spec=false>struct Engine:ArcCore<Fine,Speed>{
 static constexpr int M=2;
 using Base=ArcCore<Fine,Speed>;using Base::word;using Base::row;using Base::hist;using Base::thin;
 std::conditional_t<(Speed&2)!=0,unified18::Direct,sparse9::Direct> filter;
 gate18::Bank17<M,Speed&4?8:4> adapt;
 Map map;Storage edge;std::array<int16_t,Mean?1362:0> sums{};int t=0,record=0;int width=0;
 void baseReset(){
  adapt.reset();filter.reset();Base::reset();edge.reset(width);sums.fill(0);
 }

 lagpulse::Model12<6,9> signedKernel;
 bool writing=false,ready=false;
 lagpulse::Input12 pending{};
 void load18(const string&file,const string&root,uint64_t check=0,uint64_t edgecheck=0,uint64_t path=0,uint64_t online=0){
  this->net.read18(file,check);
  map.load(root,edgecheck);width=2048;filter.load(root,path);
  adapt.load(root+"/path18/work/Gate18.bin",online);reset();
 }
 void prepare(const string&root,uint64_t check=0,uint64_t edgecheck=0,uint64_t path=0,uint64_t online=0){
  load18(root+"/path18/work/"+(Fine?(Mean?"Wave18.bin":"Swift18.bin"):"Byte18.bin"),root,check,edgecheck,path,online);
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
  auto a=_mm_setr_epi16(32,original*2,Base::correction*8,(8*k+(k>0)-(k<0))/3,16*filter.shift/3,0,inc*8,clamp(8*(q-row),-96,96));
  auto b=_mm256_srai_epi32(_mm256_add_epi32(Base::ss,_mm256_set1_epi32(512)),10);
  auto c=_mm_packs_epi32(_mm256_castsi256_si128(b),_mm256_extracti128_si256(b,1));
  auto v=clamp96(_mm256_inserti128_si256(_mm256_castsi128_si256(a),c,1));
  auto h=clamp96(_mm256_srai_epi16(_mm256_add_epi16(Base::xx,_mm256_set1_epi16(8)),4));
  int score=Base::role==37?0:Base::amount;
  auto sig=_mm256_insert_epi16(v,clamp(score+4*k,-96,96),5);
  int n=adapt.group(t);
  adapt.features=Learner11<1,2>::choose(sig,h,adapt.mask(n));
  auto w=_mm256_madd_epi16(adapt.features,adapt.memory[n].beta.load());
  auto add=_mm_madd_epi16(_mm256_castsi256_si128(sig),Base::slot().weights());
  auto sum4=_mm_add_epi32(_mm_add_epi32(_mm256_castsi256_si128(w),_mm256_extracti128_si256(w,1)),_mm_sll_epi32(add,_mm_cvtsi32_si128(6+(Base::token>>13))));
  sum4=_mm_add_epi32(sum4,_mm_srli_si128(sum4,8));
  int sum=_mm_cvtsi128_si32(_mm_add_epi32(sum4,_mm_srli_si128(sum4,4)));
  int step=clamp(up11(sum,8)+((Base::residue+32)>>6),-4096,4096);
  return project11(q,step);
 }
 int query(const Event&e,const Side&s){

  if constexpr(Spec)thin=(e.role==31)&&((int(e.r)+32)&511)<64;
  else thin=(!hist.ongoing && e.role!=37 && ((this->masks[e.role]>>max(0,len(min(int(e.r),511-e.r))-1))&1));
  t=e.role==37?37+epkind(s.line):e.role;
  int inc=(thin||t==37||t==38)?0:edge.read(t,map);
  int q=Base::query8(e,s,inc,t,filter);
  if(thin){writing=false;return record=q;}
  int r=q;
  if(Mean&&e.role!=37){
   auto&v=sums[e.c];int w=v,k=min(q,511-q),cap=min(24,(k+3)>>2);
   {
    r=q-clamp(addr14::rd(w,9+max(0,7-len(k))),-cap,cap);
    v=clamp(w+addr14::rd((r-e.u)*1024-w,10),-32767,32767);
   }
  }
  record=r;
  writing=word.pass();
  if(!writing)return adapt.pending=project(r,e.role==37?0:fix3::scaleof(e.u),inc);
  if(!ready||r!=512)throw std::runtime_error("missing position for a direct sign");
  ready=false;
  return signedKernel.predict(pending,lagpulse::prior6);
 }
 inline void commit(int y){
  Base::commit(y);
  if(!writing){filter.write(row,record,y,hist.ongoing);if(!thin)adapt.observe(t,y);}
  if(Edge||!thin)edge.push<0>(t,record,y);
  if(writing)signedKernel.commit(y);
 }
};


using Light=Engine<true,3>;
using Push=Engine<true,3,true,true>;
using Flag=Engine<true,3,true,false,true>;
}
