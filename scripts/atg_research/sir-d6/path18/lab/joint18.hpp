#pragma once
#include "sparse9.hpp"
#include "bytes17.hpp"
#include "addr14.hpp"
#include "lag12.hpp"
#include "priors12.hpp"
namespace learn18 {
using namespace edge7;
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
struct Carrier{
  alignas(32)int16_t V[1536][16]{};
  inline __m256i expand(int i)const{return _mm256_load_si256((const __m256i*)V[i]);}
  template<class Net>void init(const Net&p){for(int i=0;i<1536;i++)_mm256_store_si256((__m256i*)V[i],p.expand(i));}
  void take(const string&key){
   if(key[0]=='V'){ifstream z("path18/work/"+key+".exp",ios::binary);z.read((char*)V,sizeof V);assert(z&&z.peek()==EOF);return;}
   ifstream f("path18/work/"+key+".map",ios::binary);
   int n=stoi(key.substr(1)),scale=stoi(key.substr(key.find("_")+1));
   vector<int>v(1536);
   for(int&x:v){x=f.get();if(n>256)x+=256*f.get();assert(x>=0&&x<n);}
   vector<int8_t>t(n*16);f.read((char*)t.data(),n*16);assert(f&&f.peek()==EOF);
   for(int i=0;i<1536;i++)for(int j=0;j<16;j++)V[i][j]=int16_t(scale*t[v[i]*16+j]);
  }
};
template<bool Lite>struct ArcCore{
 ArcData<Lite> net;
 Carrier carrier;
 int token=0,amount=0,residue=0;
 static inline int mergeRow(int u,int step){
  if(abs(step)<=48)return code3(u,step);
  int sign=step<0;
  const auto&a=e10::oddsRatio[sign?step+96:step];
  unsigned v=(2*u+1)*a.num,w=(1023-2*u)*a.den;
  if(sign)w*=8;else v*=8;
  return int((uint64_t(v)<<9)/(v+w));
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

 __m256i xx{},ss{},tangent{};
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
   same=carrier.expand(word.in(0));
   for(int i=1;i<5;i++)same=_mm256_add_epi16(same,carrier.expand(word.in(i)));
   for(int i=6;i<11;i++)same=_mm256_add_epi16(same,carrier.expand(word.in(i)));
   if(!word.kind)same=_mm256_add_epi16(same,z);
  }
  hist.part=s.val[12];
  auto b=_mm256_add_epi16(same,carrier.expand(word.in(5)));
  feed=_mm256_add_epi16(b,carrier.expand(word.in(11)));
  auto x=_mm256_add_epi16(feed,_mm256_loadu_si256((const __m256i*)state.h));
  token=net.alias[word.id];
  auto d=_mm256_sll_epi16(net.unpack(slot().read),_mm_cvtsi32_si128((token>>9)&15));
  for(int i=1;i<4;i++)d=_mm256_add_epi16(d,net.extra(word.out(i)-Events));
  if(word.kind)d=_mm256_add_epi16(d,projected);
  correction=role==37?0:fix3::scaleof(word.r)-fix3::scaleof(e.u);
  auto v=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)net.move[96+word.group]));
  d=_mm256_add_epi16(d,_mm256_mulhrs_epi16(_mm256_mullo_epi16(v,_mm256_set1_epi16(clamp(correction,-16,16))),_mm256_set1_epi16(2944)));
  auto p=_mm256_madd_epi16(x,d);xx=x;ss=p;tangent=d;auto a=_mm_add_epi32(_mm256_extracti128_si256(p,1),_mm256_castsi256_si128(p));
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
  if(!hist.ongoing)net.write(state,word,feed,y,value9(y),slot());
 }
};
template<int M,bool Mean>struct Engine:ArcCore<true>{
 static constexpr bool Lite=true;
 using Base=ArcCore<Lite>;using Base::word;using Base::row;using Base::hist;
 sparse9::Direct filter;
 byte17::Bank17<M> adapt;
 Map map;Storage edge;std::array<int16_t,Mean?1362:0> sums{};int t=0,record=0;int width=0;
 void baseReset(){
  adapt.reset();filter.reset();Base::reset();edge.reset(width);sums.fill(0);
 }

 lagpulse::Model12<6,9> signedKernel;
 bool writing=false,ready=false;
 lagpulse::Input12 pending{};
 void prepare(const string&root,uint64_t check=0,uint64_t edgecheck=0,uint64_t path=0,uint64_t online=0){
  this->net.read9(root+(Lite?"/path15/work/Arc384.dat":"/path15/work/Arc512.dat"),check);
  this->carrier.init(this->net);
  map.load(root,edgecheck);width=2048;filter.load(root,path);
  adapt.load(root+"/path17/work/"+(M==1?"One17.bin":Mean?"Pair17.bin":"Lean17.bin"),online);reset();
 }
 int join=0;
 void action(string key){
  stringstream fp(key);string s;
  while(getline(fp,s,'+')){
   if(s=="ref")continue;
   if(s=="null"){for(auto&u:this->net.records)memset(u.prior,119,16);continue;}
   if(s[0]=='I'||s[0]=='V')this->carrier.take(s);
   else{
    ArcData<true>dat{};dat.read9("path18/work/"+s+".dat",0);
    if(s[0]=='A'||s[0]=='H'){
     for(int i=0;i<384;i++)memcpy(this->net.records+i,dat.records+i,24);
     memcpy(this->net.alias,dat.alias,sizeof dat.alias);
     join=(s[0]=='A');
    }else if(s[0]=='W' ||s[0]=='Q')
     for(int i=0;i<384;i++)memcpy(this->net.records[i].write,dat.records[i].write,32);
    else if(s[0]=='P'){
     for(int i=0;i<384;i++)memcpy(this->net.records[i].prior,dat.records[i].prior,16);
     for(int i=0;i<1424;i++)this->net.alias[i]=(this->net.alias[i]&8191)|(dat.alias[i]&~8191);
    }
    else if(s[0]=='L')this->net.lift=dat.lift;
    else if(s[0]=='C')memcpy(this->net.code,dat.code,3072);
    else if(s[0]=='M')memcpy(this->net.move,dat.move,2304);
    else if(s[0]=='T'){
     memcpy(this->net.rest,dat.rest,sizeof dat.rest);memcpy(this->net.exp,dat.exp,sizeof dat.exp);
    }
    else assert(false);
   }
  }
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
 __m256i xx0{},cx{},xh{};
 inline int project(int q,int original,int inc){
  using namespace forecast11;
  int k=Base::stage;
  auto a=_mm_setr_epi16(32,original*2,Base::correction*8,(8*k+(k>0)-(k<0))/3,16*filter.shift/3,0,inc*8,clamp(8*(q-row),-96,96));
  auto b=_mm256_srai_epi32(_mm256_add_epi32(Base::ss,_mm256_set1_epi32(512)),10);
  auto c=_mm_packs_epi32(_mm256_castsi256_si128(b),_mm256_extracti128_si256(b,1));
  auto v=clamp96(_mm256_inserti128_si256(_mm256_castsi128_si256(a),c,1));
  auto h=clamp96(_mm256_srai_epi16(_mm256_add_epi16(Base::xx,_mm256_set1_epi16(8)),4));
  __m256i X;
  int score=Base::role==37?0:Base::amount;
  auto w=adapt.read(t,v,h,X,score+4*k);
  xx0=X;cx=_mm256_insert_epi16(v,clamp(score+4*k,-96,96),5);xh=h;
  if(this->join==1)X=cx;
  auto table=_mm_loadu_si128((const __m128i*)Base::slot().prior);
  auto coeff=[](__m128i x){return _mm256_cvtepi8_epi16(_mm_sub_epi8(_mm_and_si128(x,_mm_set1_epi8(15)),_mm_set1_epi8(7)));};
  auto add=_mm256_add_epi32(_mm256_madd_epi16(X,coeff(table)),_mm256_madd_epi16(h,coeff(_mm_srli_epi16(table,4))));
  int sum=sum11(_mm256_add_epi32(w,_mm256_sll_epi32(add,_mm_cvtsi32_si128(6+(Base::token>>13)))));
  int step=clamp(up11(sum,8)+((Base::residue+32)>>6),-4096,4096);
  return project11(q,step);
 }
 int query(const Event&e,const Side&s){

  t=e.role==37?37+epkind(s.line):e.role;
  int inc=(t==37||t==38)?0:edge.read(t,map);
  int q=Base::query8(e,s,inc,t,filter);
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
  if(!writing){filter.write(row,record,y,hist.ongoing);adapt.observe(t,y);}
  edge.push<0>(t,record,y);
  if(writing)signedKernel.commit(y);
 }
};
using Pair=Engine<2,true>;
using Lean=Engine<2,false>;
using One=Engine<1,false>;
}
