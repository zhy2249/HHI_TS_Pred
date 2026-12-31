#pragma once
#include "bank23.hpp"
#include "read23.hpp"
#include "path18.hpp"
#include "planes24.hpp"
#include "mapped24.hpp"
#include "carrier24.hpp"
namespace post24{

using namespace bank23;
struct DirectSlot15 {
 int shift=0,part=0;
 bool ongoing=false,level=false;
 void reset(){ongoing=level=false;shift=part=0;}
 void open(const Atom&a){level=a.kind==1;shift=0;}
 void finish(int,int y){ongoing=level&&y&&part<7;}
};
template<int Form,int Mode,bool Pack>struct ArcCore{
 Data23<Form,Pack> net;
 __m256i shared{};
 uint64_t tag5=~0ULL,tag10=~0ULL;
 static inline uint64_t key5(const U *p){
  uint32_t x;std::memcpy(&x,p,4);
  return x|(uint64_t(p[4])<<32);
 }
 inline void gather(){
  auto a=key5(word.key),b=key5(word.key+6)|(uint64_t(word.kind)<<40);
  if(a!=tag5){
   tag5=a;
   auto i=net.expand(word.in(0));
   auto j=_mm256_add_epi16(net.expand(word.in(1)),net.expand(word.in(2)));
   auto k=_mm256_add_epi16(net.expand(word.in(3)),net.expand(word.in(4)));
   shared=_mm256_add_epi16(i,_mm256_add_epi16(j,k));
  }else if(b==tag10)return;
  tag10=b;
  auto v=_mm256_add_epi16(net.expand(word.in(6)),net.expand(word.in(7)));
  auto w=_mm256_add_epi16(net.expand(word.in(8)),net.expand(word.in(9)));
  same=_mm256_add_epi16(_mm256_add_epi16(shared,net.expand(word.in(10))),_mm256_add_epi16(v,w));
 }
 int f=0,method=0,writepick=0,filterpick=0,form=0;const int16_t*fit=nullptr;
 carry24::Run path;
 int secondary=0;
 int raw=0,final=0;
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
 struct Field:Atom{
  static inline int slot22(unsigned x,unsigned den){
   if(!den||(den&(den-1)))return quant(x,den);
   return int(min((8*x+den/2)>>__builtin_ctz(den),7u));
  }
 inline void bind(const Event&e,const Side&z){
  r=e.role==37?512:e.r;y=e.y;
  if(e.role==37&&(z.line==4160||z.line==4648)){id=65535;return;}
  int a=e.role==37?1363+ep_site(z.line):e.c;
  int g=e.role==37?min(47,37+epkind(z.line)):int(e.role);
  assert(a<Events&&g<48);id=a;group=g;
  int delta=e.r-e.u;
  band=e.role==37?16:e.r/16;grade=min(7,len(abs(delta)))+(delta<0?8:0);
  auto&f=e.extra;const auto*t=z.val;
  key[0]=f.quality;key[1]=pack(e.lw/2,e.lh/2);key[2]=pack(e.depth,e.plane);
  key[3]=4*(e.phase%16)+min(3,int(e.mode));key[4]=min(63,int(z.layer)*8+(e.skip&1)*4+2*(e.merge&1)+(e.extra.quality>>5));
  key[5]=f.recency;
  if(e.role==37){
   kind=2;
   key[6]=pack(t[3],t[4]);key[7]=pack(t[0],t[1]);key[8]=e.earlier;key[9]=e.prefix&63;key[10]=pack(t[2],t[0]-t[1]);key[11]=pack(e.already,e.run);
  }else if(which(e)>=0){
   kind=1;
   int x=t[2],yv=t[3],u=t[4],v=t[5],w=t[0],h=t[1],s=t[6];
   key[6]=pack(3+x-u,3+yv-v);key[7]=pack(s/2,t[8]);key[8]=pack(logbin(x+yv),logbin(u+v));
   key[9]=pack(t[15],logbin(max(0,int(t[14])-t[15])));key[10]=pack(slot22(x,w),slot22(yv,h));key[11]=pack(e.role==31?t[7]:7,t[12]);
  }else{
   kind=0;key[6]=f.sp;key[7]=f.occupied;key[8]=f.fr;key[9]=f.route;key[10]=f.legal;key[11]=f.shape;
  }

 }
 } word{};
 int row=512;
 unsigned role=0;
 DirectSlot15 hist;

 __m256i xx{},ss{};
 State state;
 __m256i z{},projected{},feed{},same{};

 U reg=0;
 void reset(){
  shared=_mm256_setzero_si256();tag5=tag10=~0ULL;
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
 template<class Policy>inline int query8(Event e,const Side&s,int advance,int tag,Policy&filter){
  raw=e.u;role=e.role;bool repeat=hist.ongoing;
  const int orig=e.r;
  int reduced=role==37?256:route24::step24(e.u,amount,method);
  int shadow=method==8?e.r:reduced;
  if(role!=37)e.r=filterpick==1?e.u:filterpick==2?orig:shadow;
  if(repeat){
   assert(which(e)==1&&s.val[12]>0&&s.val[12]<=7);
   word.id=e.c;word.r=e.r;word.group=role;word.band=e.r>>4;
   int d=int(e.r)-e.u;word.grade=min(7,len(abs(d)))+8*(d<0);
   word.key[5]=e.extra.recency;word.key[11]=pack(reg,s.val[12]);
  }else{
   word.bind(e,s);if(word.pass())return row=512;
   hist.open(word);
   if(word.kind==1){
    reg=role==31?min(6,int(e.r)/72):7;

   }
   gather();
  }
  hist.part=s.val[12];
  auto b=_mm256_add_epi16(same,net.expand(word.in(5)));
  if(!word.kind)b=_mm256_add_epi16(b,z);
  feed=_mm256_add_epi16(b,net.expand(word.in(11)));
  auto x=_mm256_add_epi16(feed,_mm256_loadu_si256((const __m256i*)state.h));
  token=net.alias[word.id];
  auto d=_mm256_sll_epi16(decoded(slot().read),_mm_cvtsi32_si128((token>>9)&7));
  const int g=word.group;
  int k=e.role==37?0:amount;
  int x0=e.role==37?256:e.u;
  if(fit){
   auto t0=fit+g*48;
   auto a=_mm256_loadu_si256((const __m256i*)t0);
   auto b=_mm256_loadu_si256((const __m256i*)(t0+16));
   auto c=_mm256_loadu_si256((const __m256i*)(t0+32));
   auto mul=[](__m256i v,int s){return _mm256_mulhrs_epi16(_mm256_slli_epi16(v,2),_mm256_set1_epi16(s*128));};
   int s0=2*((clamp(k,-127,127)+1)>>1);
   int r0=(x0>>1)-128;
   d=_mm256_add_epi16(d,a);
   d=_mm256_add_epi16(d,mul(b,s0));
   if(f<8||f>=16&&f<20)d=_mm256_add_epi16(d,mul(c,r0));
   if(f>=8)d=_mm256_add_epi16(d,net.extra(48+((f>=20?shadow:x0)>>4)));
  }else{
   auto l=role==37?512:shadow;
   int dx=(role==37?0:l-e.u);int j=min(7,len(abs(dx)))+8*(dx<0);
   d=_mm256_add_epi16(d,net.extra(word.group));
   d=_mm256_add_epi16(d,net.extra(48+(role==37?16:l>>4)));
   d=_mm256_add_epi16(d,net.extra(80+j));
   int h=role==37?0:(form==1?fix3::scaleadd(route24::raw_step(amount)):fix3::scaleof(l)-fix3::scaleof(e.u));
   auto v=net.move(96+word.group);
   d=_mm256_add_epi16(d,_mm256_mulhrs_epi16(_mm256_mullo_epi16(v,_mm256_set1_epi16(clamp(h,-16,16))),_mm256_set1_epi16(2944)));
  }
  if(word.kind)d=_mm256_add_epi16(d,projected);
  if(e.role!=37)word.r=writepick==1?e.u:writepick==2?orig:shadow;
  auto p=_mm256_madd_epi16(x,d);xx=x;ss=p;auto a=_mm_add_epi32(_mm256_extracti128_si256(p,1),_mm256_castsi256_si128(p));
  a=_mm_add_epi32(a,_mm_srli_si128(a,8));a=_mm_add_epi32(a,_mm_srli_si128(a,4));
  int exact=path.combine(e,s,_mm_cvtsi128_si32(a),amount,s.val[12],repeat);int tick=clamp(int(rnd(exact,14)),-48,48);
  int fine=clamp(exact,-48*16384,48*16384)-tick*16384;
  stage=tick;
  int act=filter.read(word,e,s,tag,repeat,tick,advance);
  int total=tick+act+advance;
  int tail=abs(total)<48?fine:0,delta=clamp(total,-48,48);
  if(role==37){residue=tail;return row=mapped24::row(word.r,delta);}
  int z0=amount*4096+delta*16384+tail;
  int nearest=(z0+8192)>>14;residue=z0-nearest*16384;
  return row=mapped24::row(e.u,nearest);
 }
 inline void commit(int y){
  if(word.pass())return;
  hist.finish(row,y);
  if(!hist.ongoing){
   int z=role==37?0:amount;
   int base=clamp(addr14::rd(355*z,9),-128,128);
   int v=(Form==4||Form==5)?base:(Form==3||Form==6)?value9(y):clamp(addr14::rd(355*(z+4*stage),9),-128,128);
   int prob=Mode==2?(role==37?512:raw):Mode==3?final:word.r;
   net.template write<Mode>(state,word,feed,y,v,token&511,prob,role==37?0:secondary,base);
  }
 }
};
template<int W,int R,bool Var,bool Pack,bool Mean=true,int Form=2,int Mode=1>struct Engine:ArcCore<Form,Mode,Pack>{
 using Base=ArcCore<Form,Mode,Pack>;using Base::word;using Base::row;using Base::hist;
 unified18::Direct filter;
 root23::Live<W,R,Var> adapt;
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
  adapt.load(file+".pulse",online);reset();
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
  if(!writing)return adapt.read(*this,t,e.role==37?256:e.u,inc);
  if(!ready||r!=512)throw std::runtime_error("missing position for a direct sign");
  ready=false;
  return signedKernel.predict(pending,lagpulse::prior6);
 }
 inline void commit(int y){
  Base::commit(y);
  if(!writing){filter.write(row,record,y,hist.ongoing);adapt.observe(y);}
  edge.push<0>(t,record,y);
  if(writing)signedKernel.commit(y);
 }
};

}
