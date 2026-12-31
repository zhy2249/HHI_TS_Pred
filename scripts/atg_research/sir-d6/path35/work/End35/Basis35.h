#pragma once
#include "compact33.hpp"
#include "merge29.hpp"
#include "route33.hpp"
namespace physical35 {
struct Tail {
 int8_t slope[2][24],raw[6][3];
 static inline __m128i unpack(const int8_t*q){return step28::Chain<8,true>::read8(q);}
 int dot(int n,__m128i x,__m128i z,__m128i f)const{
  auto*a=slope[n];auto w=_mm_madd_epi16(x,unpack(a));
  auto b=_mm_madd_epi16(z,unpack(a+8));auto c=_mm_madd_epi16(f,unpack(a+16));
  return step28::dot(_mm_add_epi32(w,_mm_add_epi32(b,c)));
 }
};
struct Empty{};
template<int Mode>struct Reader:std::conditional_t<Mode==2,Tail,Empty>{
 using Key=delta30::Key;
 using Aux=compact29::Params<1,false>;
 using Vec=step28::Record<8,true>;
 struct Slope{int8_t u[8],v[8];};
 step28::Table<160,8,true> fixed;
 Aux rates[34];
 Slope readout[Mode==2?34:37];
 int8_t temporal[37][8];
 local33::Sum<4,4> book;
 void load(const std::string&file,uint64_t expect){
  uint64_t key=0;std::ifstream in(file,std::ios::binary);
  auto input=[&](auto&v){
   in.read((char*)&v,sizeof v);if(!in)throw std::runtime_error("D6-35 length mismatch");
   for(size_t j=0;j<sizeof v;j++)key=key*65599+((const uint8_t*)&v)[j];
  };
  input(fixed);input(rates);input(readout);input(temporal);input(book);
  if constexpr(Mode==2){input(this->slope);input(this->raw);}
  if(in.peek()!=EOF||key!=expect)throw std::runtime_error("D6-35 model mismatch");
  for(auto c:fixed.slot)if(c>=160)throw std::runtime_error("D6-35 slot");
 }
 struct Mid{int score,slope;__m128i x,z;};
 struct Unused{};
 struct Model:std::conditional_t<Mode==2,Mid,Unused>{
  using Base=compact29::Forecaster<1,6,false>;
  using Temp=typename Base::Temporary;
  step28::Chain<8,true> h;
  compact29::Memory<1> live[34];
  __m128i outer,context,derivative;
  uint64_t saved;
  unsigned suffix,anchor;
  int tilt,residual;
  struct Temporary{
   __m128i start,term,zero;
   int k,slot,s;
   unsigned role;
  };
  static inline __m128i get(const int8_t*x){return step28::Chain<8,true>::read8(x);}
  static inline int bank(int role){return role<=13?role:role>=17?role-3:13;}
  static inline uint64_t lanes(uint32_t v){return ((uint64_t(v)<<28)|v)&0x0f0f0f0f0f0f0f0full;}
  static inline __m128i expand(uint64_t v){return _mm_slli_epi16(_mm_sub_epi16(_mm_cvtepu8_epi16(_mm_cvtsi64_si128(v)),_mm_set1_epi16(32)),6);}
  void reset(){
   h.reset();std::memset(live,0,sizeof live);saved=0;suffix=0;anchor=0;tilt=residual=0;derivative=_mm_setzero_si128();
   if constexpr(Mode==2){this->score=this->slope=0;this->x=this->z=_mm_setzero_si128();}
  }
  template<class P>inline void enter(const P&path,const Reader&m){
   const auto&a=path.a;const auto&b=path.evidence;
   int w=a.lw,h0=a.lh,area=w+h0;
   auto rel=[&](int left,int top){return left?std::clamp(4+area-left-top,1,7):0;};
   int q=32*std::min(1,int(a.inter))+std::clamp((int(a.qp)-64)/2,0,31);
   Key k{};k.coding(rel(a.lw0,a.lh0)*8+rel(a.aw0,a.ah0),Key::code((int(b.support[0])+b.support[1])>>1,int(b.pieces[0])+b.pieces[1]),Key::code(b.highest[0],b.highest[1]),std::min(63,int(a.legal)));
   outer=m.book.template read<1>(k);
   context=_mm_setr_epi16(q-32,(area-8)*8,(w-h0)*8,(int(a.depth)-3)*16,0,0,0,0);
  }
  template<class P>inline void begin(const P&p,const Reader&m){
   auto&a=p.a;
   int x=int(a.x)-1,y=int(a.y)-1;
   unsigned j=64+std::clamp(4*(int(a.step)-1)+int(a.state),0,63);
   unsigned q=192+std::min(48,Key::code(p.spectra[3],int(p.spectra[2])-int(p.spectra[3])));
   unsigned t=391+Key::code(3+int(a.x)-int(p.spectra[0]),3+int(a.y)-int(p.spectra[1]));
   auto*w=m.book.term;
   saved=lanes(w[j])+lanes(w[q])+lanes(w[t]);
   suffix=263+16*std::min(3,std::max(0,x+y-1)/2)+4*std::min(3,int(a.nz)-1);
  }
  inline __m128i field(const Reader&m,int k)const{return expand(saved+lanes(m.book.term[suffix+std::min(3,k)]));}
  inline __m128i advance(const Reader&m,const Vec&v,int r,__m128i p,__m128i F,int s)const{
   auto decay=_mm_slli_epi16(_mm_cvtepu8_epi16(_mm_loadl_epi64((const __m128i*)v.decay)),7);
   auto carry=_mm_sub_epi16(_mm_mulhrs_epi16(decay,p),F);
   auto gate=_mm_mullo_epi16(get(m.temporal[r]),_mm_srai_epi16(F,6));
   auto token=_mm_mulhrs_epi16(_mm_slli_epi16(get(v.drive[0]),5),_mm_set1_epi16(s*128));
   return _mm_add_epi16(carry,_mm_add_epi16(gate,token));
  }
  inline int tail(const Reader&m,int k,int raw){
   if(k==2){
    auto f=_mm_sub_epi16(this->z,_mm_srai_epi16(_mm_add_epi16(h.h[0],_mm_set1_epi16(4)),3));
    this->score=m.dot(0,this->x,this->z,f);
    this->slope=m.dot(1,this->x,this->z,f);
   }else this->score+=this->slope;
   auto*t=m.raw[k-2];int v=(raw>>1)-128;
   return step28::row(raw,this->score+64*t[0]+v*t[1]+((v*v)>>7)*t[2]+tilt);
  }
  template<class P,class B>inline unsigned fast(Temporary&t,const Reader&m, unsigned c,const P&p,int raw,const B&prob){
   auto g=e10::families[c];
   int k=g==13?int(p.a.kind):g==12?0:-1;
   t.k=k;
   if constexpr(Mode==2){
    if(k>=2){
     t.role=unsigned(12+std::min(4,k));t.slot=13;t.s=int(anchor&65535)-32768;
     return tail(m,k,raw);
    }
   }
   unsigned r,pair;
   if constexpr(Mode){
    if(k>=2){r=unsigned(12+std::min(4,k));pair=anchor;}
    else pair=choice33::score(p,c,raw,prob,r);
   }else pair=choice33::score(p,c,raw,prob,r);
   if(k==1)anchor=pair;
   if(k==0||(k==1&&p.a.edge))begin(p,m);
   int ss=int(pair&65535)-32768;int slot=bank(r);
   t.s=ss;t.slot=slot;t.role=r;
   auto F=k<0?outer:field(m,k);
   auto &v=m.fixed.get(c);auto&d=live[slot];
   auto&move=m.readout[Mode==2?slot:r];
   uint64_t fields=64u|(uint64_t(pair^0x80008000u)<<16)|(uint64_t(uint16_t((raw>>1)-128))<<48);
   auto x=_mm_unpacklo_epi64(_mm_cvtsi64_si128(fields),context);
   auto z0=_mm_add_epi16(h.h[0],F);
   auto z=_mm_srai_epi16(_mm_add_epi16(z0,_mm_set1_epi16(4)),3);
   auto u=_mm_mulhrs_epi16(get(move.u),_mm_set1_epi16(256*((raw>>1)-128)));
   auto a=_mm_mulhrs_epi16(_mm_slli_epi16(get(move.v),2),_mm_set1_epi16(ss*128));
   auto w=_mm_add_epi16(get(v.w),_mm_add_epi16(a,u));
   if constexpr(!Mode)h.h[0]=advance(m,v,r,z0,F,ss);
   else if(k<0)h.h[0]=advance(m,v,r,z0,F,ss);
   if(k>=1){
    int base=64*ss+step28::dot(_mm_add_epi32(_mm_madd_epi16(w,z),_mm_madd_epi16(get(v.correction),x)));
    if(k==1){
     tilt=(step28::dot(_mm_madd_epi16(x,_mm_mulhrs_epi16(d.d[0],_mm_set1_epi16(8192))))+32)>>6;
     derivative=_mm_mulhrs_epi16(_mm_slli_epi16(x,4),_mm_load_si128((const __m128i*)m.rates[slot].k[0]));residual=0;
     if constexpr(Mode==2){this->x=_mm_insert_epi16(x,(base+32)>>6,0);this->z=z;}
    }
    return step28::row(raw,base+tilt);
   }
   auto b=Base::blend(get(v.correction),d.d[0]);
   auto y=_mm_add_epi32(_mm_madd_epi16(b,x),_mm_madd_epi16(_mm_slli_epi16(w,6),z));
   int score=64*ss+((step28::dot(y)+32)>>6);
   t.start=d.d[0];t.term=_mm_mulhrs_epi16(_mm_slli_epi16(x,4),_mm_load_si128((const __m128i*)m.rates[slot].k[0]));
   int q=step28::row(raw,score);
   t.zero=_mm_mulhrs_epi16(t.term,_mm_set1_epi16(-32*(2*q+1)));
   return q;
  }
  inline void post(const Temporary&t,const Reader&m,int c,int row,int bin){
   const int k=t.k;
   if(k>=1)residual+=1024*bin-2*row-1;
   if constexpr(Mode){
    if(k>=1&&bin&&k<7)return;
    if(k==0&&bin){live[t.slot].d[0]=_mm_adds_epi16(t.start,_mm_add_epi16(t.zero,t.term));return;}
   }
   auto&v=m.fixed.get(c);
   if constexpr(Mode){
    if(k>=0){auto F=field(m,k);h.h[0]=advance(m,v,t.role,_mm_add_epi16(h.h[0],F),F,t.s);}
   }
   h.apply(v,bin,t.s);
   auto&d=live[t.slot].d[0];
   if(k<1){
    d=_mm_adds_epi16(t.start,_mm_add_epi16(t.zero,_mm_and_si128(_mm_set1_epi16(-bin),t.term)));
   }else if(!bin||k==7){
    int carry=(residual+512)>>10,low=residual-carry*1024;
    auto extra=_mm_add_epi16(_mm_mullo_epi16(derivative,_mm_set1_epi16(carry)),_mm_mulhrs_epi16(derivative,_mm_set1_epi16(low*32)));
    d=_mm_adds_epi16(d,extra);
   }
  }
 };
};
}
