from twentyone import *
from makeprobe18 import pop
def gen():
 s=(lab21/'line21.hpp').read_text().replace('namespace line21','namespace joint21')
 s=s.replace('template<bool Fine>struct Data18:Source18<Fine>', 'template<int Form>struct Data21:Source18<true>')
 s=s.replace(' U drift[144][8]{};',''' // Form 0 = total, 1 = reuse, 2 = dual, 3 = full, 4 = direct, 5 = direct + offset, 6 = center
 static constexpr int records21=Form==0||Form==6?1:Form==1||Form==4?2:Form==3?4:3;
 U drift[48][8]{};
 U matrix[records21][96][8]{};''')
 s=s.replace('decoded(drift[k],8)','decoded(drift[k-96],8)')
 s=pop(s,' template<int Speed>inline __m256i update','  auto x=Instance<false>::get4(event',r''' template<int Source>inline void write(State&s,const Atom&f,__m256i b,int y,int drive,int ix,int probability,int secondary,int rawDrive)const{
''')
 s=pop(s,'  auto k=update<','  u=_mm256_max_epi16',r'''  int bit=2*f.group+y;
  int pr=probability==512?512:2*probability+1;
  int factor=64+64*y-((pr+8)>>4);
  auto cp=_mm256_loadu_si256((const __m256i*)code[f.group]);
  auto k=_mm256_maddubs_epi16(_mm256_set1_epi16(int16_t(64+256*factor)),cp);
  auto hist=_mm256_loadu_si256((const __m256i*)s.h);
  auto lim=_mm256_max_epi16(_mm256_set1_epi16(-6000),_mm256_min_epi16(_mm256_set1_epi16(6000),b));
  auto adjust=_mm256_mulhrs_epi16(_mm256_slli_epi16(lim,2),_mm256_slli_epi16(k,2));
  auto mul=[&](int j,int value){return _mm256_mullo_epi16(decoded(matrix[j][bit],8),_mm256_set1_epi16(value));};
  auto u=_mm256_sub_epi16(v,adjust);
  u=_mm256_add_epi16(u,mul(0,2*drive));
  if constexpr(Form==3)u=_mm256_add_epi16(u,mul(1,2*rawDrive));
  if constexpr(Form!=0&&Form!=6){
   auto a=mul(Form==3?2:1,secondary);
   u=_mm256_add_epi16(u,_mm256_srai_epi16(_mm256_add_epi16(a,_mm256_set1_epi16(1)),1));
  }
  if constexpr(Form==2||Form==3||Form==5)
   u=_mm256_add_epi16(u,_mm256_slli_epi16(decoded(matrix[records21-1][bit],8),6));
''')
 s=pop(s,'  if constexpr(Speed&1)','static_assert(sizeof(Data18',r'''  _mm256_storeu_si256((__m256i*)s.h,_mm256_add_epi16(u,_mm256_mulhrs_epi16(a,diff)));
 }
};
''')
 s=s[:s.index('static_assert(sizeof(Data18')]+'''static_assert(sizeof(Data21<0>)==28112);
static_assert(sizeof(Data21<1>)==28880);
static_assert(sizeof(Data21<2>)==29648);
static_assert(sizeof(Data21<3>)==30416);
}
'''
 put(lab21/'bank21.hpp',s)
 s=(lab21/'run21.hpp').read_text().replace('line21.hpp','bank21.hpp').replace('namespace line21','namespace joint21')
 s=s.replace('template<bool Fine,int Speed>struct ArcCore{','template<int Form,int Mode>struct ArcCore{')
 s=s.replace(' Data18<Fine> net;', ' Data21<Form> net;\n int secondary=0;')
 s=pop(s,'  if(!hist.ongoing)',' std::conditional_t<',r'''  if(!hist.ongoing){
   int z=role==37?0:amount;
   int base=clamp(addr14::rd(355*z,9),-128,128);
   int v=(Form==4||Form==5)?base:(Form==3||Form==6)?value9(y):clamp(addr14::rd(355*(z+4*stage),9),-128,128);
   int prob=Mode==2?(role==37?512:raw):Mode==3?final:word.r;
   net.template write<Mode>(state,word,feed,y,v,token&511,prob,role==37?0:secondary,base);
  }
 }
};
template<int Form,int Mode,bool Mean=true>struct Engine:ArcCore<Form,Mode>{
 using Base=ArcCore<Form,Mode>;using Base::word;using Base::row;using Base::hist;
''')
 s=pop(s,' std::conditional_t<',' Map map;',r''' unified18::Direct filter;
 gate18::Bank17<2,4> adapt;
''')
 s=pop(s,' void prepare(const string&root',' void enter(const Spot&s)',r''' void prepare(const string&root,uint64_t check=0,uint64_t edgecheck=0,uint64_t path=0,uint64_t online=0){
  load18(root+"/path21/work/Split21.bin",root,check,edgecheck,path,online);
 }
''')
 s=s[:s.index('using Exact=')]+'}\n'
 put(lab21/'model21.hpp',s)
if __name__=='__main__':gen()
