from twentysix import *
def gen():
 a=(lab24/'bank24.hpp').read_text().replace('bank24','bank26')
 a=a[:a.index('static_assert(sizeof(Data24')]+'}\n'
 a=a.replace('template<int F>struct Data24:Source23<true>{',r'''template<int N,bool Direct> struct Dictionary {
 static_assert((N==256||N==320||N==384)&&(!Direct||N==256));
 U index[1536],rows[(Direct?0:16)+N*(Direct?16:8)];
 inline const U* select(unsigned kind)const{
  return rows+(Direct?0:16)+((kind==1)?0:(N-256)*(Direct?16:8));
 }
 inline __m128i fetch(const U*page,unsigned i)const{
  if constexpr(Direct)return _mm_loadu_si128((const __m128i*)(page+16*index[i]));
  auto q=Instance<false>::get4(page+8*index[i]);
  return _mm_shuffle_epi8(_mm_loadu_si128((const __m128i*)rows),q);
 }
 void validate()const{
  for(int g=0;g<3;g++){
   int low[16]{},high[16]{};
   for(int i=0;i<12;i++){
    int lo[16],hi[16];std::fill_n(lo,16,127);std::fill_n(hi,16,-128);
    auto p=select(i<6?1:g);
    for(int j=0;j<64;j++){
     auto x=fetch(p,64*(i+(i>=6?6*g:0))+j);int8_t z[16];memcpy(z,&x,16);
     for(int k=0;k<16;k++){lo[k]=min(lo[k],int(z[k]));hi[k]=max(hi[k],int(z[k]));}
    }
    for(int k=0;k<16;k++){low[k]+=lo[k];high[k]+=hi[k];}
   }
   for(int k=0;k<16;k++)if(low[k]<-128||high[k]>127)throw runtime_error("D6-26 signed lift");
  }
 }
};
template<int N,bool Direct>struct Data26:Dictionary<N,Direct>{
 static constexpr int F=18;''')
 a=a.replace('D6-24','D6-26')
 put(lab26/'bank26.hpp',a)
 b=(lab24/'joined24.hpp').read_text().replace('bank24','bank26').replace('joined24','joined26').replace('common24','common26').replace('D6-24','D6-26')
 b=b.replace('template<int F>struct ArcCore','template<int N,bool Direct>struct ArcCore').replace('Data24<F> net;','Data26<N,Direct> net;')
 b=b.replace('template<int F,bool Mean=true>struct Engine','template<int N,bool Direct,bool Mean=true>struct Engine').replace('ArcCore<F>','ArcCore<N,Direct>')
 b=b.replace('__m256i shared{};','__m128i shared{},same{};').replace('feed{},same{};','feed{};').replace('shared=_mm256_setzero_si256();','shared=same=_mm_setzero_si128();').replace('feed=same=_mm256_setzero_si256();','feed=_mm256_setzero_si256();')
 i=b.index('  if(a!=tag5)');j=b.index(' int secondary=',i)
 b=b[:i]+r'''  if(a!=tag5){
   tag5=a;
   auto p=net.select(1);
   auto x=net.fetch(p,word.in(0));
   auto y=_mm_add_epi8(net.fetch(p,word.in(1)),net.fetch(p,word.in(2)));
   auto z=_mm_add_epi8(net.fetch(p,word.in(3)),net.fetch(p,word.in(4)));
   shared=_mm_add_epi8(x,_mm_add_epi8(y,z));
  }else if(b==tag10)return;
  tag10=b;
  auto page=net.select(word.kind);
  auto v=_mm_add_epi8(net.fetch(page,word.in(6)),net.fetch(page,word.in(7)));
  auto w=_mm_add_epi8(net.fetch(page,word.in(8)),net.fetch(page,word.in(9)));
  same=_mm_add_epi8(_mm_add_epi8(shared,net.fetch(page,word.in(10))),_mm_add_epi8(v,w));
 }
'''+b[j:]
 i=b.index('  auto b=_mm256_add_epi16(same');j=b.index('  auto x=_mm256_add_epi16(feed',i)
 b=b[:i]+r'''  auto short0=_mm_add_epi8(same,net.fetch(net.select(1),word.in(5)));
  auto sum=_mm_add_epi8(short0,net.fetch(net.select(word.kind),word.in(11)));
  feed=_mm256_slli_epi16(_mm256_cvtepi8_epi16(sum),5);
  if(!word.kind)feed=_mm256_add_epi16(feed,z);
'''+b[j:]
 put(lab26/'joined26.hpp',b)
 c=(lab24/'joined24.cpp').read_text().replace('joined24','joined26').replace('D6-24','D6-26').replace('FORM24','ROWS26,DIRECT26')
 for key in ('CODE','VALUE','BASE','PULSE'):c=c.replace(key+'24',key+'26')
 put(lab26/'readout26.cpp',c.replace('path24/work','path26/work'))
 d=(lab24/'make24.py').read_text().replace('twentyfour','twentysix').replace('24','26').replace('range(23','range(25')
 d=d.replace("'-DFORM26='+q['form']","'-DROWS26='+q['rows'],'-DDIRECT26='+q['direct']")
 put(lab26/'make26.py',d)
if __name__=='__main__':gen()
