from twentyeight import *
import raw28,pack28,inspect,shlex
def gen():
 s=(lab28/'one28.hpp').read_text()
 i=s.index(' using Vector=');j=s.index('\n};\n}',i)
 s=s[:i]+r''' __m128i h[D/8];
 void reset(){for(auto&v:h)v=_mm_setzero_si128();}
 static inline __m128i read8(const int8_t*x){return _mm_cvtepi8_epi16(_mm_loadl_epi64((const __m128i*)x));}
 inline __m128i common(const Entry&r,unsigned k,int s,int i)const{
  auto a=_mm_cvtepu8_epi16(_mm_loadl_epi64((const __m128i*)(r.decay[k]+i*8)));
  auto x=_mm_mulhrs_epi16(h[i],_mm_slli_epi16(a,7));
  auto t=read8(r.drive[k]+i*8);
  return _mm_add_epi16(x,_mm_mulhrs_epi16(_mm_slli_epi16(t,5),_mm_set1_epi16(s*128)));
 }
 inline unsigned predict(const Entry&r,int raw,int s,int side,int quality,int w,int height,int depth){
  auto x=_mm_setr_epi16(64,s,side,(raw>>1)-128,quality-32,(w+height-8)*8,(w-height)*8,(depth-3)*16);
  auto sum=_mm_madd_epi16(x,read8(r.correction));
  for(int j=0;j<D/8;j++){
   auto z=_mm_srai_epi16(_mm_add_epi16(h[j],_mm_set1_epi16(4)),3);
   sum=_mm_add_epi32(sum,_mm_madd_epi16(z,read8(r.w+8*j)));
   if constexpr(Tied)h[j]=common(r,0,s,j);
  }
  return row(raw,64*s+dot(sum));
 }
 inline void apply(const Entry&r,unsigned y,int s){
  for(int j=0;j<D/8;j++){
   if constexpr(!Tied)h[j]=common(r,y,s,j);
   auto t=_mm_add_epi16(h[j],_mm_slli_epi16(read8(r.bias[y]+8*j),4));
   h[j]=_mm_max_epi16(_mm_set1_epi16(-12288),_mm_min_epi16(_mm_set1_epi16(12288),t));
  }
 }'''+s[j:]
 put(lab28/'sse28.hpp',s)
def build(host):
 gen()
 ctx=vars(raw28).copy()
 src=inspect.getsource(raw28.build).replace('out=work28/name;out.mkdir(exist_ok=True)',"out=work28/'same'/name;out.mkdir(parents=True,exist_ok=True)").replace("['-march=native',*flags]",'list(flags)').replace('D6-28','D6-28').replace("'D6-18','D6-28'", "'D6-18','D6-28'").replace(" put(out/'RouteVLC.cpp',src)"," put(out/'RouteVLC.cpp',src.replace('D6-28-R1','D6-28-R2'))")
 exec(src,ctx)
 m=inspect.getsource(pack28.make).replace('one28.hpp','sse28.hpp')
 ctx['create']=pack28.create;exec(m,ctx);ctx['make'](host,[])
if __name__=='__main__':build(sys.argv[1])
