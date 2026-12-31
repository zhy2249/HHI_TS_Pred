#pragma once
#include "law21.hpp"
#include "driver21.hpp"
#include <omp.h>
namespace pool23{
using namespace try21;
using namespace forecast11;
struct Forward:route21::Split{
 const int16_t*contrasts=nullptr;size_t n=0;
 void init(const Source&d){prepare(".");contrasts=d.signedSum.data();}
 int query(Event e,const Side&s){secondary=contrasts[n++];return route21::Split::query(e,s);}
};
template<class E>inline __m256i common(const E&z,int u,int inc){
 auto a=_mm_setr_epi16(32,(u>>2)-64,z.role==37?0:z.amount,4*z.stage,4*z.filter.shift,z.role==37?0:z.secondary,8*inc,(z.record-z.row)*8);
 auto b=_mm256_srai_epi32(_mm256_add_epi32(z.ss,_mm256_set1_epi32(512)),10);
 auto c=_mm_packs_epi32(_mm256_castsi256_si128(b),_mm256_extracti128_si256(b,1));
 return clamp96(_mm256_inserti128_si256(_mm256_castsi128_si256(a),c,1));
}
template<class E>inline __m256i hidden(const E&z){
 return clamp96(_mm256_srai_epi16(_mm256_add_epi16(z.xx,_mm256_set1_epi16(8)),4));
}
inline __m128i narrow(__m256i f){return _mm_packs_epi16(_mm256_castsi256_si128(f),_mm256_extracti128_si256(f,1));}
struct Sample{
 int8_t f[32];uint16_t raw,id;
 int16_t fine;uint16_t target;
 inline void set(Forward&z,const Event&e,int q,int y){
  auto v=common(z,e.role==37?256:e.u,z.edge.read(z.t,z.map));
  _mm_storeu_si128((__m128i*)f,narrow(v));
  _mm_storeu_si128((__m128i*)(f+16),narrow(hidden(z)));
  raw=z.record+1024*y;id=z.token&511;target=q;
  fine=(z.residue+32)>>6;
  assert(abs(fine)<=128&&id<384);
 }
};
struct Span{unsigned offset,n;};
struct Store{
 unique_ptr<Sample[]> data;vector<Span> chunks[47];
 size_t active=0;
 void collect(){
  auto all=files("train");assert(all.size()==77);
  size_t n=0;vector<size_t> offsets;
  for(auto&v:all){offsets.push_back(n);n+=v.n+v.ep;}
  assert(n==100772536);data.reset(new Sample[n]);
  vector<array<vector<Span>,47>>spans(all.size());vector<string>ids(all.size());
  #pragma omp parallel for schedule(dynamic)num_threads(2)
  for(int i=0;i<int(all.size());i++){
   auto&m=all[i];Source d(m,"train");Forward u;u.init(d);
   int t=0;unsigned off=offsets[i];vector<Sample>seq[47];
   auto flush=[&](){
    for(int j=0;j<47;j++)if(!seq[j].empty()){
     auto&g=seq[j];unsigned sz=g.size();spans[i][j].push_back({off,sz});
     assert(off+sz<=offsets[i]+d.x.n);
     memcpy(data.get()+off,g.data(),sizeof(Sample)*sz);off+=sz;g.clear();
    }
   };
   uint64_t digest=d.visit(u,[&](Forward&z,const Event&e,const Side&,int frame,int q,int y){
    if(t!=frame){flush();t=frame;}
    if(!z.writing)seq[z.adapt.group(z.t)].emplace_back().set(z,e,q,y);
   });
   flush();assert(u.n==d.x.n);
   ostringstream s;s<<m.id<<','<<d.x.n<<','<<(off-offsets[i])<<','<<digest<<'\n';ids[i]=s.str();
  }
  string meta="i,events,active,digest\n";
  for(int i=0;i<int(all.size());i++){
   meta+=ids[i];
   for(int j=0;j<47;j++)for(auto z:spans[i][j]){chunks[j].push_back(z);active+=z.n;}
  }
  assert(active==89401447);
  p5::save5("path23/tables/samples.csv",meta.data(),meta.size());
  cerr<<"captured "<<active<<" pulses, "<<long(data.get()!=nullptr)*n*sizeof(Sample)<<" bytes"<<endl;
 }
};
struct alignas(64) Vec{float f[16]{};};
struct alignas(64) Weights{Vec intercept,gains[2];};
constexpr float unit=355.f/(1<<24),scale=4*355.f/(1<<23); // effective trace: x(y-p)/16, gain factor 355/2^22
constexpr float unit_gain=355.f/(1<<22);
struct Input{
 int8_t f[16];uint16_t raw,id;int16_t fine;uint16_t target;
 void assign(const Sample&s,int mask){for(int j=0;j<16;j++)f[j]=s.f[j+((mask>>j)&1)*16];raw=s.raw;id=s.id;fine=s.fine;target=s.target;}
};
constexpr int G23=384;
struct Params{
 Weights task[47];float dc[G23]{};
};
}
