from eighteen import *
def gen():
 u=(lab17/'small17.hpp').read_text()
 head=u[u.index('struct DirectSlot15'):u.index('template<bool Lite>struct ArcRecord')]
 s=u[u.index('template<bool Lite>struct ArcCore'):u.index('using Pair=Engine')]
 for a,b in [
 ('template<bool Lite>struct ArcCore','template<bool Fine,int Speed>struct ArcCore'),
 ('ArcData<Lite>', 'Data18<Fine>'),('ArcRecord<Lite>','Atom18'),
 ('net.unpack(slot().read)','decoded(slot().read)'),
 ('_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)net.move[96+word.group]))','net.move(96+word.group)'),
 ('net.write(state,word,feed,y,value9(y),slot())','net.template write<Speed>(state,word,feed,y,value9(y),token&511)'),
 ('template<int M,bool Mean>struct Engine:ArcCore<true>','template<bool Fine,int Speed,bool Mean=true>struct Engine:ArcCore<Fine,Speed>'),
 (' static constexpr bool Lite=true;',' static constexpr int M=2;'),
 ('using Base=ArcCore<Lite>','using Base=ArcCore<Fine,Speed>'),
 (' void prepare(const string&root,',' void load18(const string&file,const string&root,'),
 ('this->net.read9(root+(Lite?"/path15/work/Arc384.dat":"/path15/work/Arc512.dat"),check);','this->net.read18(file,check);'),
 ('adapt.load(root+"/path17/work/"+(M==1?"One17.bin":Mean?"Pair17.bin":"Lean17.bin"),online);','adapt.load(root+"/path17/work/Pair17.bin",online);'),
 (' void enter(const Spot&s)', ''' void prepare(const string&root,uint64_t check=0,uint64_t edgecheck=0,uint64_t path=0,uint64_t online=0){
  load18(root+"/path18/work/"+(Fine?"Wave18.bin":"Byte18.bin"),root,check,edgecheck,path,online);
 }
 void enter(const Spot&s)''')]:
  assert a in s,a;s=s.replace(a,b)
 i=s.index('  __m256i X;');j=s.index('  int step=clamp',i)
 s=s[:i]+'''  int score=Base::role==37?0:Base::amount;
  auto sig=_mm256_insert_epi16(v,clamp(score+4*k,-96,96),5);
  int n=adapt.group(t);
  adapt.features=Learner11<1,2>::choose(sig,h,adapt.data[n].choose);
  auto w=_mm256_madd_epi16(adapt.features,adapt.memory[n].beta.load());
  auto add=_mm_madd_epi16(_mm256_castsi256_si128(sig),Base::slot().weights());
  auto sum4=_mm_add_epi32(_mm_add_epi32(_mm256_castsi256_si128(w),_mm256_extracti128_si256(w,1)),_mm_sll_epi32(add,_mm_cvtsi32_si128(6+(Base::token>>13))));
  sum4=_mm_add_epi32(sum4,_mm_srli_si128(sum4,8));
  int sum=_mm_cvtsi128_si32(_mm_add_epi32(sum4,_mm_srli_si128(sum4,4)));
'''+s[j:]
 put(lab18/'core18.hpp','#pragma once\n#include "bank18.hpp"\nnamespace direct18{\n'+head+s+'}\n')
if __name__=='__main__':gen()
