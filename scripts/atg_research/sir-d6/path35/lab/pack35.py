from thirtyfive import *
from orbitpack34 import model
from make13 import stamp
from pack24 import deposit
def plans():
 v=(lab35/'path35.hpp').read_text().split('constexpr Plan plans[]={')[1].split('};')[0]
 z=[tuple(map(int,g))for g in re.findall(r'\{(\d),(\d),(\d),(\d)\}',v)]
 assert len(z)==18
 return z
def emit(save=True):
 g=(lab34/'reader34.hpp').read_text().replace('fieldwire','pathwire35')
 a=g.index('template<int N,int Bits,bool Free>struct Wrapper')
 g=g[:a]+'}\n'
 i=g.index('   auto F=m.book.template read<method>(key);')
 j=g.index('   auto x=',i)
 g=g[:i]+'''   __m128i F;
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
''' +g[j:]
 g+=(lab35/'read35.hpp').read_text().replace('#pragma once','').replace('#include "reader34.hpp"','').replace('fieldwire','pathwire35')
 if save:put(lab35/'deploy35.hpp',g)
 assert (lab35/'deploy35.hpp').read_text()==g
def pack(save=True):
 entries=[]
 for i,(score,tie,end,n)in enumerate(plans()):
  for k in range(2):
   name=f'P{i}e{k}';src=work35/f'P{i}p{k}.f32';out=work35/(name+'.bin');data=model(src,n)
   if save:deposit(out,data)
   assert data==out.read_bytes()
   entries.append(dict(label=name,id=i,score=score,tied=tie,end=end,N=n,phase=k,source=sha(src),decoder=sha(out),stamp=stamp(out)[:-3]))
 if save:save35('options',entries)
 assert tab35('options')==[{k:str(v)for k,v in z.items()}for z in entries]
 return entries
if __name__=='__main__':
 emit()
 if 'emit'not in sys.argv:
  commands=sum([[str(r['id']),r['label'],r['stamp']]for r in pack()],[])
  subprocess.run([work35/'score35',*commands],check=True)
