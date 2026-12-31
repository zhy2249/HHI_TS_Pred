from twentyfour import *
def gen():
 s=(lab23/'link23.hpp').read_text().replace('namespace link23{','#include "planes24.hpp"\n#include "mapped24.hpp"\nnamespace flat24{')
 s=s.replace(' int secondary=0;',' int f=0,method=0,writepick=0,filterpick=0,form=0;const int16_t*fit=nullptr;\n int secondary=0;')
 s=s.replace('inline int query8(const Event&e,','inline int query8(Event e,')
 s=s.replace('  raw=e.u;role=e.role;bool repeat=hist.ongoing;',r'''  raw=e.u;role=e.role;bool repeat=hist.ongoing;
  const int orig=e.r;
  int reduced=role==37?256:route24::step24(e.u,amount,method);
  int shadow=method==8?e.r:reduced;
  if(role!=37)e.r=filterpick==1?e.u:filterpick==2?orig:shadow;''')
 s=s[:s.index('  for(int i=1;i<4;i++)d=')]+r'''  const int g=word.group;
  int k=e.role==37?0:amount;
  int x0=e.role==37?256:e.u;
  if(fit){
   auto t0=fit+g*48;
   auto a=_mm256_loadu_si256((const __m256i*)t0);
   auto b=_mm256_loadu_si256((const __m256i*)(t0+16));
   auto c=_mm256_loadu_si256((const __m256i*)(t0+32));
   auto mul=[](__m256i v,int s){return _mm256_mulhrs_epi16(v,_mm256_set1_epi16(s*128));};
   int s0=2*((clamp(k,-127,127)+1)>>1);
   int r0=(x0>>1)-128;
   d=_mm256_add_epi16(d,a);
   d=_mm256_add_epi16(d,_mm256_mulhrs_epi16(b,_mm256_set1_epi16(s0*512/4)));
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
'''+s[s.index('  auto p=_mm256_madd_epi16'):]
 # Coefficients are signed integers, the two multipliers act in 1/64 units.
 s=s.replace('return _mm256_mulhrs_epi16(v,_mm256_set1_epi16(s*128));','return _mm256_mulhrs_epi16(_mm256_slli_epi16(v,2),_mm256_set1_epi16(s*128));')
 s=s.replace('_mm256_mulhrs_epi16(b,_mm256_set1_epi16(s0*512/4))','mul(b,s0)')
 s=s.replace('code3(word.r,delta)','mapped24::row(word.r,delta)').replace('mergeRow(e.u,nearest)','mapped24::row(e.u,nearest)')
 s=s.replace('int prob=Mode==2?', 'int prob=Mode==2?')
 put(lab24/'flat24.hpp',s)
if __name__=='__main__':gen()
