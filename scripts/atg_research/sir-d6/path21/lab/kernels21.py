from twentyone import *
def gen():
 s=(lab18/'bank18.hpp').read_text().replace('namespace direct18','namespace line21').replace('D6-18','D6-21')
 s=s.replace('rest[96][16]{},code[384][8]{};','rest[96][16]{};\n int8_t code[48][16][2]{};')
 s=s.replace('sizeof(Data18<false>)==28112','sizeof(Data18<false>)==26576').replace('sizeof(Data18<true>)==29648','sizeof(Data18<true>)==28112')
 s=s.replace(' template<int Speed>inline void write(State&s,const Atom&f,__m256i b,int y,int drive,int ix)const{',''' template<int Speed>inline __m256i update(int g,int r,int y,int probability)const{
  int j=min(3,r>>7);
  int h=7-2*j+8*y;
  int v=4+256*h;
  if constexpr(Speed&8){
   int c=probability==512?512:2*probability+1;
   v=32+256*(64*(1+y)-((c+8)>>4));
  }
  auto t=_mm256_maddubs_epi16(_mm256_set1_epi16(int16_t(v)),_mm256_loadu_si256((const __m256i*)code[g]));
  if constexpr(Speed&16){
   if constexpr(!(Speed&8))t=_mm256_slli_epi16(t,3);
   auto p=_mm256_add_epi16(t,_mm256_set1_epi16(640));
   return _mm256_slli_epi16(_mm256_max_epi16(_mm256_set1_epi16(-1280),_mm256_min_epi16(_mm256_set1_epi16(2560),p)),3);
  }else{
   t=_mm256_srai_epi16(t,Speed&8?8:5);
   return _mm256_slli_epi16(_mm256_max_epi16(_mm256_set1_epi16(-5),_mm256_min_epi16(_mm256_set1_epi16(10),_mm256_add_epi16(t,_mm256_set1_epi16(3)))),11);
  }
 }
 template<int Speed>inline void write(State&s,const Atom&f,__m256i b,int y,int drive,int ix,int probability)const{''')
 s=s.replace('auto k=decoded(code[keyRow(4,f,y)],5);','auto k=update<Speed>(f.group,f.r,y,probability);')
 i=s.index('  if constexpr(Speed&1)');j=s.index('  u=_mm256_max_epi16',i)
 b=s[i:s.index('  }else{',i)].replace('if constexpr(Speed&1){','{').replace('_mm256_slli_epi16(k,11)','k')
 s=s[:i]+b+'  }\n'+s[j:]
 put(lab21/'line21.hpp',s)
 v=(lab18/'run18.hpp').read_text().replace('bank18.hpp','line21.hpp').replace('namespace direct18','namespace line21')
 v=v.replace(' int token=', ' int raw=0,final=0;\n int token=').replace('  role=e.role;bool repeat','  raw=e.u;role=e.role;bool repeat')
 v=v.replace('value9(y),token&511);','value9(y),token&511,Speed&32?final:Speed&64?raw:word.r);')
 v=v.replace('  Base::commit(y);','  Base::final=adapt.pending;Base::commit(y);')
 v=v.replace('root+"/path18/work/"+(Fine?(Mean?"Wave18.bin":"Swift18.bin"):"Byte18.bin")','root+"/path21/work/Line21.bin"')
 v=v[:v.index('using Wave=')]+'''using Exact=Engine<true,3>;
using Soft=Engine<true,19>;
using Direct=Engine<true,11>;
using Both=Engine<true,27>;
using Truth=Engine<true,43>;
using Smooth=Engine<true,59>;
using Old=Engine<true,75>;
using First=Engine<true,91>;
}
'''
 put(lab21/'run21.hpp',v)
if __name__=='__main__':gen()
