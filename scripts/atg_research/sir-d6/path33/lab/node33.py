from build33 import *
def emit():
 base=(lab33/'fold33.hpp').read_text().replace('namespace fused33','namespace node33')
 beg=base.index('template<int N,class T>');end=base.index('template<int N,int Bits',beg)
 base=base[:beg]+base[end:]
 i=base.index('  template<int method=0>inline int predict')
 j=base.index('   int index=m.fixed.slot',i)
 base=base[:i]+r'''  __m128i outer,context;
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
     auto v=rows[k.id(j)];
     packed+=((uint64_t(v)<<28)|v)&0x0f0f0f0f0f0f0f0full;
    }
    outer=_mm_cvtepu8_epi16(_mm_cvtsi64_si128(packed));
   }else{
    outer=m.book.template read<0>(k);
   }
   context=_mm_setr_epi16(quality-32,(area-8)*8,(w-h)*8,(int(a.depth)-3)*16,0,0,0,0);
   if constexpr(N==8){
    auto base=_mm_cvtsi64_si128(uint64_t(rows[512+Key::code(w,h)])+(uint64_t(rows[640+quality])<<32));
    context=_mm_unpacklo_epi64(context,base);
   }else if constexpr(Bits==4)outer=_mm_slli_epi16(_mm_sub_epi16(outer,_mm_set1_epi16(32)),6);
  }
  template<class P>inline __m128i observe(const P&path,const Reader&m,unsigned role,int raw){
   auto&a=path.a;
   auto F=outer;
   if(coeff(role)){
    Key k{};
    k.coefficient(int(a.x)-1,int(a.y)-1,a.step,a.state,int(a.nz)-1,a.kind,path.spectra[2],path.spectra[3]);
    if constexpr(N==4)F=m.book.template read<1>(k);
    else{
     uint64_t packed=0;
     for(int j=0;j<4;j++){
      auto v=m.book.term[k.id(j)];
      packed+=((uint64_t(v)<<28)|v)&0x0f0f0f0f0f0f0f0full;
     }
     F=_mm_cvtepu8_epi16(_mm_cvtsi64_si128(packed));
    }
   }
   if constexpr(N==8){
    uint64_t u[4]={uint32_t(_mm_extract_epi32(context,2)),m.book.term[576+std::min(63,int(a.phase)*4+std::min(3,int(a.mode)))],
      uint32_t(_mm_extract_epi32(context,3)),m.book.term[704+(raw>>3)]};
    uint64_t pack=0;
    for(auto v:u)pack+=((v<<28)|v)&0x0f0f0f0f0f0f0f0full;
    F=_mm_slli_epi16(_mm_sub_epi16(_mm_add_epi16(F,_mm_cvtepu8_epi16(_mm_cvtsi64_si128(pack))),_mm_set1_epi16(64)),6);
   }
   return F;
  }
  template<class P>inline int fast(Temporary&tmp,unsigned role,const Reader&m,int ctx,const P&path,int raw,unsigned packed,int s){
'''+base[j:]
 i=base.index('   auto F=m.book.template read<method>')
 j=base.index('   auto p=',i)
 base=base[:i]+r'''   auto F=observe(path,m,role,raw);
   uint64_t fields=64u|(uint64_t(packed^0x80008000u)<<16)|(uint64_t(uint16_t((raw>>1)-128))<<48);
   auto x=_mm_unpacklo_epi64(_mm_cvtsi64_si128(fields),context);
'''+base[j:]
 base=base[:base.index('template<int N,int Bits,bool Free>struct Wrapper')]+'}\n'
 put(lab33/'node33.hpp',base)
def cached(host,label,setting,source='Pair'):
 base=pathof(label,source)
 h=Path(host).resolve();d=h/'source/Lib/DecoderLib'
 dest=pathof(label,setting);dest.mkdir(exist_ok=True,parents=True)
 body=(base/'RouteBin.cpp').read_text().replace('"fold33.hpp"','"node33.hpp"').replace('fused33::','node33::')
 i=body.index('  const int right=value')if '  const int right=value'in body else body.index('  const int right=int(value')
 j=body.index('  uint32_t lpsRange',i)
 body=body[:i]+'''  const unsigned row=stage2::state.fast(temp,role,stage2::model,ctxId,path,raw,value,left);
'''+body[j:]
 body=body.replace('void select(unsigned code){','void enter33(const e10::State&s){state.enter(s,model);}\\n void select(unsigned code){'.replace('\\n','\n'))
 body=body.replace('path.start();stage2::state.reset();','path.start();stage2::state.reset();stage2::enter33(path);')
 assert body.count('enter33(')==2
 put(dest/'RouteBin.cpp',body)
 put(dest/'Ratio28.h',(work30/label/'Ratio28.h').read_text())
 ss=(d/'CABACReader.cpp').read_text().replace('#include "CABACReader.h"','#include "CABACReader.h"\nnamespace stage2 {void enter33(const e10::State&);}')
 ss=ss.replace('    p.evidence={};','    p.evidence={};\n    stage2::enter33(p);')
 call='    e10::enterNode(m_binDecoder.path, cs, partitioner, canSpl, cuRestrictedLeft[ch], cuRestrictedAbove[ch]);'
 ss=ss.replace(call,call+'\n    stage2::enter33(m_binDecoder.path);')
 assert ss.count('stage2::enter33(')==2
 put(dest/'Syntax.cpp',ss)
 objs=[work21/'Split21/Ctx.o',work30/label/'RouteVLC.o']
 for stem in ['RouteBin','Syntax']:
  obj=dest/(stem+'.o')
  subprocess.run(opts(host,'DecoderLib')+['-c',dest/(stem+'.cpp'),'-o',obj],check=True)
  objs.append(obj)
 link(host,objs,app(label,setting));print(label,setting,sha(app(label,setting)),flush=True)
if __name__=='__main__':
 emit()
 for label in sys.argv[2:]:
  if not (pathof(label,'Pair')/'RouteBin.cpp').exists():make(sys.argv[1],label,'Pair')
  cached(sys.argv[1],label,'Node')

