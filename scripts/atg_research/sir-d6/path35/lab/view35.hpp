#pragma once
#include "add34.hpp"
#include "orbit34.hpp"
#include "merge29.hpp"
namespace view35 {
using delta30::Key;
inline bool coeff(int t){return t==31||(t>=13&&t<=16);}
template<int N,class T>inline Key source(const T&path,int role,int raw,int quality){
 Key k{};
 const auto&a=path.a;const auto&b=path.evidence;
 if constexpr(N>4)k.common(raw,a.lw,a.lh,a.depth,a.phase,a.mode,a.plane,quality,0,0,0,0);
 if(coeff(role)){
  k.coefficient(int(a.x)-1,int(a.y)-1,a.step,a.state,int(a.nz)-1,a.kind,path.spectra[2],path.spectra[3]);
 }else{
  int area=int(a.lw)+a.lh;
  auto rel=[&](int w,int h){return w?std::clamp(4+area-w-h,1,7):0;};
  k.coding(rel(a.lw0,a.lh0)*8+rel(a.aw0,a.ah0),
   Key::code((int(b.support[0])+b.support[1])>>1,int(b.pieces[0])+b.pieces[1]),
   Key::code(b.highest[0],b.highest[1]),std::min(63,int(a.legal)));
 }
 return k;
}
template<int N,int Bits,bool Free>struct Reader{
 using Aux=compact29::Params<1,false>;
 using Vec=step28::Record<8,true>;
 struct Slope{int8_t u[8],v[8];};
 step28::Table<160,8,true> fixed;
 Aux rates[37];
 Slope readout[37];
 int8_t temporal[Free?160:37][8];
 delta30::SumOrbit<N,Bits> book;
 void load(const std::string&file,uint64_t expect){
  uint64_t key=0;std::ifstream in(file,std::ios::binary);
  auto input=[&](auto&v){
   in.read((char*)&v,sizeof v);if(!in)throw std::runtime_error("D6-30 length mismatch");
   for(size_t j=0;j<sizeof v;j++)key=key*65599+((const uint8_t*)&v)[j];
  };
  input(fixed);input(rates);input(readout);input(temporal);input(book);
  if(in.peek()!=EOF||key!=expect)throw std::runtime_error("D6-30 model mismatch");
  for(auto c:fixed.slot)if(c>=160)throw std::runtime_error("D6-30 slot");
 }
 using Base=compact29::Forecaster<1,6,false>;
 struct Model:Base{
  using Temporary=typename Base::Temporary;
  __m128i current,Z,field;int partial;
  template<int method=0>inline int predict(Temporary&tmp,int role,const Reader&m,int ctx,const Key&key,int raw,int s,int c,int quality,int w,int ht,int depth){
   int index=m.fixed.slot[ctx];auto&v=m.fixed.items[index];auto&g=m.readout[role];auto&d=this->live[role];
   __m128i F;
   if constexpr(N==8){
    if(key.v[0]<64){
     uint64_t sum=0;
     for(int j=0;j<4;j++){
      auto v=m.book.term[key.id(j)];
      sum+=((uint64_t(v)<<28)|v)&0x0f0f0f0f0f0f0f0full;
     }
     auto u=_mm_cvtepu8_epi16(_mm_cvtsi64_si128(sum));
     F=_mm_slli_epi16(_mm_sub_epi16(u,_mm_set1_epi16(32)),6);
    }else F=m.book.template read<method>(key);
   }else F=m.book.template read<method>(key);
   auto x=_mm_setr_epi16(64,s,c,(raw>>1)-128,quality-32,(w+ht-8)*8,(w-ht)*8,(depth-3)*16);
   auto p=_mm_add_epi16(this->h.h[0],F);
   auto z=_mm_srai_epi16(_mm_add_epi16(p,_mm_set1_epi16(4)),3);
   auto read8=[](const int8_t*x){return step28::Chain<8,true>::read8(x);};
   auto scalar=_mm_set1_epi16(s*128);
   auto u=_mm_mulhrs_epi16(read8(g.u),_mm_set1_epi16(256*((raw>>1)-128)));
   auto a=_mm_mulhrs_epi16(_mm_slli_epi16(read8(g.v),2),scalar);
   auto r=_mm_slli_epi16(_mm_add_epi16(read8(v.w),_mm_add_epi16(a,u)),6);
   auto b=Base::blend(read8(v.correction),d.d[0]);
   auto y=_mm_add_epi32(_mm_madd_epi16(b,x),_mm_madd_epi16(r,z));
   current=x;Z=z;field=F;
   partial=64*s+step28::dot(_mm_add_epi32(_mm_madd_epi16(read8(v.correction),x),_mm_madd_epi16(_mm_srai_epi16(r,6),z)));
   int score=64*s+((step28::dot(y)+32)>>6);
   auto decay=_mm_slli_epi16(_mm_cvtepu8_epi16(_mm_loadl_epi64((const __m128i*)v.decay)),7);
   auto carry=_mm_mulhrs_epi16(decay,Free?this->h.h[0]:p);
   if constexpr(!Free)carry=_mm_sub_epi16(carry,F);
   auto coeff=_mm_slli_epi16(read8(m.temporal[Free?index:role]),7);
   auto term=_mm_mulhrs_epi16(coeff,_mm_slli_epi16(F,2));
   auto impulse=_mm_mulhrs_epi16(_mm_slli_epi16(read8(v.drive[0]),5),scalar);
   this->h.h[0]=_mm_add_epi16(carry,_mm_add_epi16(term,impulse));
   tmp.a[0]=d.d[0];tmp.b[0]=_mm_mulhrs_epi16(_mm_slli_epi16(x,4),_mm_load_si128((const __m128i*)m.rates[role].k[0]));
   int out=step28::row(raw,score);
   tmp.zero[0]=_mm_mulhrs_epi16(tmp.b[0],_mm_set1_epi16(-32*(2*out+1)));
   return out;
  }
 };
};
}


#include "path35.hpp"
namespace test35{
using namespace batch35;
template<int N>struct Run{
 using Reader=view35::Reader<N,4,0>;using State=typename Reader::Model;
 Reader weights;
 State memory;
 typename State::Temporary temp;
 int amount=0,secondary=0,id=-1,role=-1,k=-1,A=0,C=0;
 batch35::Plan settings{};
 delta30::Key key{};
 __m128i old{};
 void reset(){memory.reset();id=-1;A=C=0;}
 template<class E,class S>inline int query(const E&e,const S&s){
  if(e.role==37){id=-1;return 512;}
  id=e.c;role=e.role;
  k=-1;
  if(view35::coeff(role)){
   auto*t=s.val;k=t[12];
   if(k==1){A=amount;C=secondary;}
   if(settings.score&&k>0){
    amount=settings.score==1?A:0;secondary=settings.score==1?C:0;
   }
   key.coefficient(t[2],t[3],t[6],t[7],t[8],k,t[14],t[15]);
   geometric(key,t[2],t[3],t[4],t[5],t[8],k,e.extra.quality,e.mode,e.lw,e.lh,e.plane,t[13]);
   stage(key,settings.common);
  }else key.coding(e.extra.sp,e.extra.occupied,e.extra.fr,e.extra.legal);
  old=memory.h.h[0];
  return memory.template predict<1>(temp,role,weights,id,key,e.u,amount,secondary,e.extra.quality,e.lw,e.lh,e.depth);
 }
 inline void commit(int y){
  if(id<0)return;
  memory.commit(temp,role,weights.fixed.get(id),y,amount);
  if(k>=0&&hold(settings.end,k,y))memory.h.h[0]=old;
 }
};
}
