#pragma once
#include "compact33.hpp"
#include "merge29.hpp"
namespace basis34 {
using delta30::Key;
inline bool coeff(int t){return t==31||(t>=13&&t<=16);}
template<int N,int Bits,bool Free>struct Reader{
 using Aux=compact29::Params<1,false>;
 using Vec=step28::Record<8,true>;
 struct Slope{int8_t u[8],v[8];};
 step28::Table<160,8,true> fixed;
 Aux rates[37];
 Slope readout[37];
 int8_t temporal[Free?160:37][8];
 local33::Sum<N,Bits> book;
 void load(const std::string&file,uint64_t expect){
  uint64_t key=0;std::ifstream in(file,std::ios::binary);
  auto input=[&](auto&v){
   in.read((char*)&v,sizeof v);if(!in)throw std::runtime_error("D6-34 length mismatch");
   for(size_t j=0;j<sizeof v;j++)key=key*65599+((const uint8_t*)&v)[j];
  };
  input(fixed);input(rates);input(readout);input(temporal);input(book);
  if(in.peek()!=EOF||key!=expect)throw std::runtime_error("D6-34 model mismatch");
  for(auto c:fixed.slot)if(c>=160)throw std::runtime_error("D6-34 slot");
 }
 using Base=compact29::Forecaster<1,6,false>;
 struct Model:Base{
  using Temporary=typename Base::Temporary;
  __m128i outer,context;
  template<class P>void enter(const P&path,const Reader&m){
   const auto&a=path.a;const auto&b=path.evidence;
   int w=a.lw,h=a.lh,area=w+h;
   auto rel=[&](int w0,int h0){return w0?std::clamp(4+area-w0-h0,1,7):0;};
   int quality=32*std::min(1,int(a.inter))+std::clamp((int(a.qp)-64)/2,0,31);
   Key k{};
   k.coding(rel(a.lw0,a.lh0)*8+rel(a.aw0,a.ah0),
    Key::code((int(b.support[0])+b.support[1])>>1,int(b.pieces[0])+b.pieces[1]),
    Key::code(b.highest[0],b.highest[1]),std::min(63,int(a.legal)));
   auto&rows=m.book.term;
   if constexpr(Bits==4){
    uint64_t packed=0;
    for(int j=0;j<4;j++){
     auto v=rows[m.book.index(j,k.v[j])];
     packed+=((uint64_t(v)<<28)|v)&0x0f0f0f0f0f0f0f0full;
    }
    outer=_mm_cvtepu8_epi16(_mm_cvtsi64_si128(packed));
   }else{
    outer=m.book.template read<0>(k);
   }
   context=_mm_setr_epi16(quality-32,(area-8)*8,(w-h)*8,(int(a.depth)-3)*16,0,0,0,0);
   if constexpr(N==8){
    auto base=_mm_cvtsi64_si128(uint64_t(rows[455+Key::code(w,h)])+(uint64_t(rows[583+quality])<<32));
    context=_mm_unpacklo_epi64(context,base);
   }else if constexpr(Bits==4)outer=_mm_slli_epi16(_mm_sub_epi16(outer,_mm_set1_epi16(32)),6);
  }
  template<class P>inline __m128i observe(const P&path,const Reader&m,unsigned role,int raw){
   auto&a=path.a;
   auto F=outer;
   if(coeff(role)){
    Key k{};
    k.coefficient(int(a.x)-1,int(a.y)-1,a.step,a.state,int(a.nz)-1,a.kind,path.spectra[2],path.spectra[3]);
    const int dx=std::clamp(3+int(a.x)-int(path.spectra[0]),0,7);
    const int dy=std::clamp(3+int(a.y)-int(path.spectra[1]),0,7);
    const unsigned pair=64+dx*8+dy;
    k.v[2]=pair;
    int radial=std::min(3,std::max(0,int(a.x)+a.y-3)/2);
    k.v[3]=64+16*radial+4*std::min(3,int(a.nz)-1)+std::min(3,int(a.kind));
    if constexpr(N==4)F=m.book.template read<1>(k);
    else{
     uint64_t packed=0;
     for(int j=0;j<4;j++){
      auto v=m.book.term[m.book.index(j,k.v[j])];
      packed+=((uint64_t(v)<<28)|v)&0x0f0f0f0f0f0f0f0full;
     }
     F=_mm_cvtepu8_epi16(_mm_cvtsi64_si128(packed));
    }
   }
   if constexpr(N==8){
    uint64_t u[4]={uint32_t(_mm_extract_epi32(context,2)),m.book.term[519+std::min(63,int(a.phase)*4+std::min(3,int(a.mode)))],
      uint32_t(_mm_extract_epi32(context,3)),m.book.term[647+(raw>>3)]};
    uint64_t pack=0;
    for(auto v:u)pack+=((v<<28)|v)&0x0f0f0f0f0f0f0f0full;
    F=_mm_slli_epi16(_mm_sub_epi16(_mm_add_epi16(F,_mm_cvtepu8_epi16(_mm_cvtsi64_si128(pack))),_mm_set1_epi16(64)),6);
   }
   return F;
  }
  template<class P>inline int fast(Temporary&tmp,unsigned role,const Reader&m,int ctx,const P&path,int raw,unsigned packed,int s){
   int index=m.fixed.slot[ctx];auto&v=m.fixed.items[index];auto&g=m.readout[role];auto&d=this->live[role];
   auto F=observe(path,m,role,raw);
   uint64_t fields=64u|(uint64_t(packed^0x80008000u)<<16)|(uint64_t(uint16_t((raw>>1)-128))<<48);
   auto x=_mm_unpacklo_epi64(_mm_cvtsi64_si128(fields),context);
   auto p=_mm_add_epi16(this->h.h[0],F);
   auto z=_mm_srai_epi16(_mm_add_epi16(p,_mm_set1_epi16(4)),3);
   auto read8=[](const int8_t*x){return step28::Chain<8,true>::read8(x);};
   auto scalar=_mm_set1_epi16(s*128);
   auto u=_mm_mulhrs_epi16(read8(g.u),_mm_set1_epi16(256*((raw>>1)-128)));
   auto a=_mm_mulhrs_epi16(_mm_slli_epi16(read8(g.v),2),scalar);
   auto r=_mm_slli_epi16(_mm_add_epi16(read8(v.w),_mm_add_epi16(a,u)),6);
   auto b=Base::blend(read8(v.correction),d.d[0]);
   auto y=_mm_add_epi32(_mm_madd_epi16(b,x),_mm_madd_epi16(r,z));
   int score=64*s+((step28::dot(y)+32)>>6);
   auto decay=_mm_slli_epi16(_mm_cvtepu8_epi16(_mm_loadl_epi64((const __m128i*)v.decay)),7);
   auto carry=_mm_mulhrs_epi16(decay,Free?this->h.h[0]:p);
   if constexpr(!Free)carry=_mm_sub_epi16(carry,F);
   auto gamma=read8(m.temporal[Free?index:role]);
   __m128i term;
   if constexpr(Bits==4)term=_mm_mullo_epi16(gamma,_mm_srai_epi16(F,6));
   else term=_mm_mulhrs_epi16(_mm_slli_epi16(gamma,7),_mm_slli_epi16(F,2));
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
