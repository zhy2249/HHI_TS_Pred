from eighteen import *
from makeprobe18 import pop
def generate():
 s=(lab9/'sparse9.hpp').read_text().replace('namespace sparse9','namespace unified18')
 s=s.replace('return W*rnd9<4>(rnd9<5>(v[c])*a);','return W*a*int(v[c]);')
 s=s.replace('rnd9<8>(w)','rnd9<17>(w)').replace('int x=delta+rnd9<18>(11*mass*shift);','int x=delta+rnd9<18>(11*mass*shift);')
 s=s.replace('int(b)+rnd9<2>(rnd9<4>(x*scale[j]))-rnd9<9>(b)','(511*int(b)+8*x*scale[j]+256)>>9')
 assert 'rnd9<17>'in s and '511*'in s
 put(lab18/'path18.hpp',s)
 a=(lab17/'bytes17.hpp').read_text().replace('namespace byte17','namespace gate18')
 a=a.replace('uint16_t choose;','uint8_t lo,hi;').replace('uint8_t prior,step;','uint8_t step;')
 a=a.replace('template<int M>struct alignas(32) Bank17','template<int M,int Reps>struct alignas(32) Bank17')
 a=a.replace('constexpr int width=4+16*M','constexpr int width=3+16*M').replace('(r[3]>>','(r[2]>>').replace('r[4+16','r[3+16')
 a=pop(a,' inline __m256i read(',' inline void observe(',''' inline int mask(int n)const{return int(data[n].lo)+256*data[n].hi;}
''')
 a=a.replace('++count[n]<4','++count[n]<Reps')
 a=a.replace('   auto b=_mm256_sub_epi16(a,_mm256_mulhrs_epi16(a,rate));','''   if constexpr(Reps==8)rate=_mm256_sub_epi16(_mm256_slli_epi16(rate,1),_mm256_mulhrs_epi16(rate,rate));
   auto b=_mm256_sub_epi16(a,_mm256_mulhrs_epi16(a,rate));''')
 put(lab18/'gate18.hpp',a)
 v=(lab18/'core18.hpp').read_text()
 v=v.replace('namespace direct18{','#include "gate18.hpp"\n#include "path18.hpp"\nnamespace direct18{')
 v=v.replace('sparse9::Direct filter;','std::conditional_t<(Speed&2)!=0,unified18::Direct,sparse9::Direct> filter;')
 v=v.replace('byte17::Bank17<M>','gate18::Bank17<M,Speed&4?8:4>').replace('adapt.data[n].choose','adapt.mask(n)')
 v=v.replace('/path17/work/Pair17.bin','/path18/work/Gate18.bin')
 put(lab18/'run18.hpp',v)
 u=(work17/'Pair17.bin').read_bytes()
 payload=b''.join(u[i:i+2]+u[i+3:i+36]for i in range(0,len(u),36))
 assert len(payload)==1645
 with (work18/'Gate18.bin').open('wb')as f:f.write(payload);f.flush();os.fsync(f.fileno())
 s=(lab18/'compare18.cpp').read_text().replace('core18.hpp','run18.hpp')
 s=pop(s,' vector<call>phi=', ' vector<string>parts',''' vector<call>phi={bench<pack17::Pair>,bench<Engine<true,0>>,bench<Engine<true,2>>,bench<Engine<true,3>>,bench<Engine<true,7>>,bench<Engine<true,7,false>>,bench<Engine<false,0>>,bench<Engine<false,2>>,bench<Engine<false,3>>,bench<Engine<false,7>>,bench<Engine<false,7,false>>};
''').replace('k==1||k==2||k==5','k<=5')
 put(lab18/'screen18.cpp',s)
if __name__=='__main__':generate()
