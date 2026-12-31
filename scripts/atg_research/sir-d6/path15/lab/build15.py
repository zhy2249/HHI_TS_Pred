from fifteen import *
from port12 import sub
def make():
 src=(lab11/'fused_core.hpp').read_text()
 read=src[src.index(' inline void read9'):src.index(' inline __m256i expand')]
 write=src[src.index('  auto coeff=_mm_shuffle_epi8'):src.index('static_assert(sizeof(PackedWeights')]
 pre=src[:src.index('template<bool Tiny')].replace('#include "shared11.hpp"','#include "shared11.hpp"\n#include "addr14.hpp"\n#include "lag12.hpp"\n#include "priors12.hpp"')
 model=pre+'''template<bool Lite>struct ArcRecord{
 static constexpr int stride=Lite?8:16;
 U read[stride];
 U prior[16];
 U write[2][16];
};
template<bool Lite>struct ArcData{
 uint16_t imap[1536]{};
 U input[916][Lite?8:16]{};
 uint16_t alias[1424]{};
 ArcRecord<Lite> records[Lite?384:512]{};
 U exp[48]{},rest[96][16]{},alphabet[16]{};
 U code[48*8*8]{};
 node5::Zbank lift{};
 int8_t move[144][16]{};
'''+read.replace('  if(expected', '''  for(int k:imap)if((k&1023)>=916||(k>>10)>8)throw runtime_error("bad input address");
  for(int k:alias)if((k&511)>=(Lite?384:512))throw runtime_error("bad joint address");
  if(expected''')+''' static inline __m256i unpack(const U*ptr){
  if constexpr(Lite)return _mm256_cvtepi8_epi16(_mm_sub_epi8(Instance<false>::get4(ptr),_mm_set1_epi8(7)));
  return _mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)ptr));
 }
 inline __m256i expand(int i)const{
  int a=imap[i];
  auto x=unpack(input[a&1023]);
  if constexpr(Lite)return _mm256_sll_epi16(x,_mm_cvtsi32_si128(a>>10));
  return _mm256_slli_epi16(x,3);
 }
 inline __m256i extra(int i)const{
  auto x=_mm_loadu_si128((const __m128i*)rest[i]);
  return _mm256_sll_epi16(_mm256_cvtepi8_epi16(x),_mm_cvtsi32_si128(nibble(exp,i)));
 }
 inline void write(State&s,const Atom&f,__m256i b,int y,int drive,const ArcRecord<Lite>&record)const{
  auto table=_mm_setr_epi8(0,2,4,8,16,32,64,-128,-64,-32,-16,-8,-4,-2,-1,0);
  auto x=_mm_loadu_si128((const __m128i*)record.write[y]);
  auto tag=_mm_and_si128(_mm_srli_epi16(x,4),_mm_set1_epi8(15));
  auto base=_mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)alphabet),_mm_and_si128(x,_mm_set1_epi8(15)));
'''+write+'''static_assert(sizeof(ArcData<false>)==64544);
static_assert(sizeof(ArcData<true>)==45952);
template<bool Lite>struct ArcCore{
 ArcData<Lite> net;
 int token=0;
 inline const ArcRecord<Lite>& slot()const{return net.records[token&511];}
'''
 body=src[src.index(' int correction='):src.index('\n};\n}',src.index(' int correction='))]
 body=sub(body,('fix3::roundi','addr14::rd'),('struct Empty11{void reset(){}};\n std::conditional_t<KeepBank,fix3::Bank<38>,Empty11> bank;','fix3::Bank<38> bank;'),('  auto d=net.expand(baseRead+word.id);','  token=net.alias[word.id];\n  auto d=_mm256_sll_epi16(net.unpack(slot().read),_mm_cvtsi32_si128((token>>9)&15));'),('net.expand(baseRead+word.out(i))','net.extra(word.out(i)-Events)'),('if constexpr(KeepBank)last=fix3::project(bank.target(role),role==37?512:e.u,word.r,tick);else last.step=tick;', 'last=addr14::project(bank.target(role),correction,tick);'),('if constexpr(KeepBank)fix3::observe', 'addr14::observe'),('net.write(state,word,feed,y,value9(y));','net.write(state,word,feed,y,value9(y),slot());'))
 common=src[src.index(' sparse9::Direct filter;'):]
 common=common[:common.index(' void boot')].replace('Learner11<N,B>', 'Learner11<1,2>')
 arc=model+body+'''
};
template<bool Lite>struct Arc:ArcCore<Lite>{
 using Base=ArcCore<Lite>;using Base::word;using Base::row;using Base::hist;
'''+common+'''
 lagpulse::Model12<6,9> signedKernel;
 bool writing=false,ready=false;
 lagpulse::Input12 pending{};
 void prepare(const string&root,uint64_t check=0,uint64_t edgecheck=0,uint64_t path=0,uint64_t online=0){
  this->net.read9(root+(Lite?"/path15/work/Arc384.dat":"/path15/work/Arc512.dat"),check);
  map.load(root,edgecheck);width=2048;filter.load(root,path);
  adapt.load(root+"/path11/work/S00_8.dat",online);reset();
 }
 void enter(const Spot&s){Base::begin(s);}
 void begin(const Spot&s){enter(s);edge.begin<0>(s,map);}
 void reset(){
  baseReset();signedKernel.grid.age=0;std::memset(signedKernel.grid.row,0,sizeof signedKernel.grid.row);
  writing=ready=false;
 }
 void selectSlot(int x,int y,int mag,int type,bool first){
  if(first)signedKernel.reset();
  if(ready||x<0||x>=128||y<0||y>=128||mag<1||type<0||type>3)throw std::runtime_error("illegal direct sign metadata");
  pending={uint8_t(x),uint8_t(y),uint8_t(std::min(mag,2)),uint8_t(type)};ready=true;
 }
 inline int project(int q,int original,int inc){
  using namespace forecast11;
  int k=Base::stage;
  auto a=_mm_setr_epi16(32,original*2,Base::correction*8,(8*k+(k>0)-(k<0))/3,16*filter.shift/3,8*(Base::last.step-k),inc*8,0);
  auto b=_mm256_srai_epi32(_mm256_add_epi32(Base::ss,_mm256_set1_epi32(512)),10);
  auto c=_mm_packs_epi32(_mm256_castsi256_si128(b),_mm256_extracti128_si256(b,1));
  auto v=clamp96(_mm256_inserti128_si256(_mm256_castsi128_si256(a),c,1));
  auto h=clamp96(_mm256_srai_epi16(_mm256_add_epi16(Base::xx,_mm256_set1_epi16(8)),4));
  auto query=forecast11::Learner11<1,2>::choose(v,h,adapt.masks[t]);
  adapt.slots[0]=query;
  auto w=_mm256_madd_epi16(query,adapt.state[t][0].beta.load());
  auto X=_mm256_blend_epi32(v,query,0xf0);
  X=_mm256_insert_epi16(X,clamp(8*(q-row),-96,96),7);
  auto table=_mm_loadu_si128((const __m128i*)Base::slot().prior);
  auto coeff=[](__m128i x){return _mm256_cvtepi8_epi16(_mm_sub_epi8(_mm_and_si128(x,_mm_set1_epi8(15)),_mm_set1_epi8(7)));};
  auto add=_mm256_add_epi32(_mm256_madd_epi16(X,coeff(table)),_mm256_madd_epi16(h,coeff(_mm_srli_epi16(table,4))));
  int sum=sum11(_mm256_add_epi32(w,_mm256_sll_epi32(add,_mm_cvtsi32_si128(6+(Base::token>>13)))));
  return project11(q,clamp(up11(sum,8),-4096,4096));
 }
'''.replace(' baseReset();',' baseReset();')
 arc=arc.replace(' void reset(){\n  adapt.reset()', ' void baseReset(){\n  adapt.reset()')
 tail=src[src.index(' int query(const Event&e,const Side&s){'):]
 tail=tail[:tail.index('  if(word.pass())return r;')].replace('fix3::roundi','addr14::rd')+'''  writing=word.pass();
  if(!writing)return project(r,e.role==37?0:fix3::scaleof(e.u),inc);
  if(!ready||r!=512)throw std::runtime_error("missing position for a direct sign");
  ready=false;
  return signedKernel.predict(pending,lagpulse::prior6);
 }
 inline void commit(int y){
  Base::commit(y);
  if(!writing){filter.write(row,record,y,hist.ongoing);adapt.observe(t,record,y);}
  edge.push<0>(t,record,y);
  if(writing)signedKernel.commit(y);
 }
};
using Large15=Arc<false>;
using Small15=Arc<true>;
}
'''
 put(lab15/'arc15.hpp',(arc+tail).replace('DirectSlot9','DirectSlot15'))
if __name__=='__main__':make()
