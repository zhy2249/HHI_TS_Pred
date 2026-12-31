from twentyseven import *
def gen():
 a=(lab26/'bank26.hpp').read_text().replace('namespace bank26','namespace bank27')
 a=a.replace('template<int N,bool Direct>struct Data26:Dictionary<N,Direct>{',r'''struct Pending {
 __m128i symbols{};
 int bank=0;
};
template<int K,int Bits>struct Data27:Dictionary<384,false>{
 static_assert(K==16||K==32);
 static_assert(Bits==3||Bits==4);''')
 i=a.index(' uint16_t alias');j=a.index(' unit24::Directions',i)
 a=a[:i]+r''' U address[1424]{};
 struct Slot{uint16_t tag;U read[2*Bits];U update[8];} records[384]{};
 static_assert(sizeof(Slot)==10+2*Bits);
 U prog[K][2][2][16]{};
 struct Empty{};
 struct Coarse{int8_t v[K][8];};
 [[no_unique_address]] std::conditional_t<Bits==3,Coarse,Empty> levels{};
 inline __m256i fetch27(int id,int&token,Pending&q)const{
  unsigned i=address[id]+(unsigned(id-168)<1035?0u:128u);
  auto&v=records[i];
  auto w=_mm_loadu_si128((const __m128i*)&v);
  unsigned a=_mm_extract_epi16(w,0);q.bank=a>>7;
  token=int(i+((a&127)<<9));
  __m128i tags,dir;
  if constexpr(Bits==3){
   tags=_mm_srli_si128(w,8);
   auto packed=static_cast<uint64_t>(_mm_cvtsi128_si64(w))>>16;
   constexpr uint64_t spread=0x0707070707070707ULL;
   auto fields=_mm_set_epi64x(_pdep_u64(packed>>24,spread),_pdep_u64(packed,spread));
   dir=_mm_shuffle_epi8(_mm_loadl_epi64((const __m128i*)levels.v[q.bank]),fields);
  }else{
   tags=_mm_loadl_epi64((const __m128i*)v.update);
   dir=_mm_sub_epi8(Instance<false>::get4(v.read),_mm_set1_epi8(7));
  }
  q.symbols=_mm_and_si128(_mm_unpacklo_epi8(tags,_mm_srli_epi16(tags,4)),_mm_set1_epi8(15));
  return _mm256_sll_epi16(_mm256_cvtepi8_epi16(dir),_mm_cvtsi32_si128(a&7));
 }
'''+a[j:]
 a=a.replace('D6-26','D6-27')
 i=a.index('  for(unsigned z:alias)');j=a.index('  auto a=_mm256_slli_epi16',i)
 a=a[:i]+r'''  for(auto&v:records)if((v.tag>>7)>=K)throw runtime_error("D6-27 invalid bank");
 }
 template<int Source>inline void write(State&s,const Atom&f,__m256i b,int y,int drive,const Pending&slot,int probability,int secondary,int rawDrive)const{
  const auto&p=prog[slot.bank][y];auto x=slot.symbols;
  auto base=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)p[0]),x);
  auto coeff=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)p[1]),x);
'''+a[j:]
 put(lab27/'bank27.hpp',a)
 b=(lab26/'joined26.hpp').read_text().replace('bank26','bank27').replace('joined26','joined27').replace('common26','common27').replace('D6-26','D6-27')
 b=b.replace('int N,bool Direct','int K,int Bits').replace('N,Direct','K,Bits').replace('Data26<','Data27<')
 b=b.replace(' inline const Atom18& slot()const{return net.records[token&511];}',' bank27::Pending request{};')
 b=b.replace('tag5=tag10=~0ULL;','tag5=tag10=~0ULL;request={};')
 i=b.index('  token=net.alias[word.id];');j=b.index('  d=_mm256_add_epi16(d,net.head',i)
 b=b[:i]+'  auto d=net.fetch27(word.id,token,request);\n'+b[j:]
 b=b.replace('feed,y,v,token&511,prob','feed,y,v,request,prob')
 put(lab27/'joined27.hpp',b)
 c=(lab26/'readout26.cpp').read_text().replace('joined26','joined27').replace('D6-26','D6-27').replace('ROWS26,DIRECT26','BANKS27,BITS27')
 for key in ('CODE','VALUE','BASE','PULSE'):c=c.replace(key+'26',key+'27')
 put(lab27/'readout27.cpp',c.replace('path26/work','path27/work'))
 d=(lab26/'make26.py').read_text().replace('twentysix','twentyseven').replace('26','27').replace('range(25','range(26')
 d=d.replace("'-DROWS27='+q['rows'],'-DDIRECT27='+q['direct']","'-DBANKS27='+q['K'],'-DBITS27='+q['bits']")
 put(lab27/'make27.py',d)
if __name__=='__main__':gen()
