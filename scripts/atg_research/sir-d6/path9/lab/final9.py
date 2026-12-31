from nine import *
def gen():
 s=(lab9/'dual_int.hpp').read_text()
 a=s.index('struct DualNet');b=s.index(' inline void write(')
 s=s[:a]+'''template<bool Tiny,bool Pair>struct ForecastData{
 U exp[baseWrite/2]{};
 U terms[baseWrite*(Tiny?8:16)]{};
 U alphabet[Pair?32:16]{};
 U stateCode[(Pair?8:16)*Keep]{};
 U code[48*8*8]{};
 node5::Zbank lift{};
 int8_t move[144][16]{};
 inline void read9(const string&file,uint64_t expected){
  ifstream in(file,ios::binary);in.read((char*)this,sizeof(*this));
  if(!in||in.peek()!=EOF)throw runtime_error("incorrect state file length");
  uint64_t key=0;
  for(size_t i=0;i<sizeof(*this);i++)key=key*65599+((const U*)this)[i];
  if(expected&&key!=expected)throw runtime_error("incorrect state fingerprint");
 }
 inline __m256i expand(int i)const{
  __m128i x;
  if constexpr(Tiny)x=_mm_sub_epi8(Instance<false>::get4(terms+8*i),_mm_set1_epi8(7));
  else x=_mm_loadu_si128((const __m128i*)(terms+16*i));
  return _mm256_sll_epi16(_mm256_cvtepi8_epi16(x),_mm_cvtsi32_si128(nibble(exp,i)));
 }
'''+s[b:]
 s=s.replace('  auto coeff=_mm_shuffle_epi8(table,Instance<false>::get4(alpha+id*8));','''  __m128i tag,base;
  if constexpr(Pair){
   auto x=Instance<false>::get4(stateCode+id*8);
   tag=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)alphabet),x);
   base=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)(alphabet+16)),x);
  }else{
   auto x=_mm_loadu_si128((const __m128i*)(stateCode+id*16));
   tag=_mm_and_si128(_mm_srli_epi16(x,4),_mm_set1_epi8(15));
   base=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)alphabet),_mm_and_si128(x,_mm_set1_epi8(15)));
  }
  auto coeff=_mm_shuffle_epi8(table,tag);''')
 s=s.replace('raw(baseWrite+id)','_mm256_cvtepi8_epi16(base)')
 a=s.index('static_assert(sizeof(DualNet)');b=s.index(' Atom word',a)
 s=s[:a]+'''static_assert(sizeof(ForecastData<false,false>)==94952);
static_assert(sizeof(ForecastData<true,true>)==53064);
template<bool Tiny,bool Pair>struct Predictor9{
 ForecastData<Tiny,Pair> net;
 int correction=0,stage=0;
 inline int value9(int)const{
  return clamp(fix3::roundi(355*stage,7)+8*correction,-128,128);
 }
'''+s[b:]
 a=s.index('  for(int i=1;i<(branch==7?');b=s.index('  auto p=_mm256_madd_epi16',a)
 s=s[:a]+'''  for(int i=1;i<4;i++)d=_mm256_add_epi16(d,net.expand(baseRead+word.out(i)));
  if(word.kind)d=_mm256_add_epi16(d,projected);
  correction=role==37?0:fix3::scaleof(word.r)-fix3::scaleof(e.u);
  auto v=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)net.move[96+word.group]));
  d=_mm256_add_epi16(d,_mm256_mulhrs_epi16(v,_mm256_set1_epi16(2944*clamp(correction,-16,16))));
'''+s[b:]
 # Multiply by capped 8-bit coefficient first. The alternative order would exceed the int16 lane for |correction|>=12.
 s=s.replace('_mm256_mulhrs_epi16(v,_mm256_set1_epi16(2944*clamp(correction,-16,16)))','_mm256_mulhrs_epi16(_mm256_mullo_epi16(v,_mm256_set1_epi16(clamp(correction,-16,16))),_mm256_set1_epi16(2944))')
 s=s.replace('raw_input=role==37?512:e.u;stage=tick;','stage=tick;')
 a=s.index('template<class Policy,bool Track');b=s.index(' void begin(const Spot',a)
 s=s[:a]+'''template<bool Tiny,bool Pair,bool Large=true>struct Host9: Predictor9<Tiny,Pair>{
 using Base=Predictor9<Tiny,Pair>;using Base::word;using Base::row;using Base::hist;
 path8::Coding8<Large> filter;
 Map map;Storage edge;int16_t sums[1362]{};int t=0,record=0;int width=0;
 void reset(){
  filter.reset();Base::reset();edge.reset(width);fill_n(sums,1362,0);
 }
 void boot(const string&root,uint64_t datahash=0,uint64_t edgehash=0,uint64_t pathhash=0){
  string tag=Tiny?"F4":"F8";tag+=Pair?"1":"0";
  this->net.read9(root+"/path9/work/"+tag+".dat",datahash);map.load(root,edgehash);width=2048;filter.load(root,pathhash);reset();
 }
'''+s[b:]
 s=s.replace('Physics9::','Base::').replace('returned=record=r;','record=r;').replace('  if(Track){','  {')
 s=s[:s.index('namespace future9')]
 put(lab9/'integer9.hpp',s)
if __name__=='__main__':gen()
