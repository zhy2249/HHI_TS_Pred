from twentytwo import *
from make13 import stamp
import shlex
def generate():
 s=(lab22/'trace22.hpp').read_text()
 def edit(a,b):
  nonlocal s
  assert s.count(a)==1
  s=s.replace(a,b)
 edit('   same=net.expand(word.in(0));','   if constexpr(LEVEL22!=9){\n   same=net.expand(word.in(0));')
 edit('   if(!word.kind)same=_mm256_add_epi16(same,z);','   if(!word.kind)same=_mm256_add_epi16(same,z);\n   }')
 edit('  hist.part=s.val[12];','''  hist.part=s.val[12];
  if constexpr(LEVEL22==9){
   uint32_t x[3];memcpy(x,word.key,12);
   return row=int((x[0]+x[1]+x[2]+word.id+word.grade+word.band)&511);
  }''')
 edit('  auto p=_mm256_madd_epi16(x,d);','''  if constexpr(LEVEL22==8)d=_mm256_set1_epi16(int16_t(1+word.grade+word.band));
  auto p=_mm256_madd_epi16(x,d);''')
 edit('int exact=_mm_cvtsi128_si32(a);int tick=',r'''int exact=_mm_cvtsi128_si32(a);
  if constexpr(LEVEL22==7||LEVEL22==8)return row=exact&511;
  int tick=''')
 put(lab22/'phase22.hpp',s)
 u=(lab22/'metrics22.cpp').read_text().replace('trace22.hpp','phase22.hpp').replace('if constexpr(LEVEL22>=5)','if constexpr(LEVEL22==5||LEVEL22==6)')
 u=u.replace(' return same22(model->query(curr,s),curr.role==37);',''' if constexpr(LEVEL22==10){
  // consume the measured front-end fields only, after their extraction
  uint32_t a[3],b[4];memcpy(a,&curr.extra,12);memcpy(b,&s.val[0],16);
  unsigned x=a[0]+a[1]+a[2]+b[0]+b[1]+b[2]+b[3]+curr.r+curr.c+curr.run+curr.earlier;
  model->ready=false;
  return same22(x&511,curr.role==37);
 }
 return same22(model->query(curr,s),curr.role==37);''')
 u=u.replace('if constexpr(LEVEL22<5)model->commit(y);','if constexpr(LEVEL22!=5&&LEVEL22!=6&&LEVEL22!=10)model->commit(y);')
 put(lab22/'partial22.cpp',u)
def build(host,levels):
 import inspect,profile22
 s=inspect.getsource(profile22.build).replace('assert 0<=k<=6','assert 7<=k<=10').replace('metrics22.cpp','partial22.cpp')
 env=vars(profile22).copy();exec(s,env);env['build'](host,levels)
if __name__=='__main__':
 generate();build(p/'e10-q2/HHI',range(7,11))
