#pragma once
#include "label28.hpp"
#include "affine28.hpp"
namespace quick28{
constexpr int units=16,L=2048,Warm=96;
inline uint16_t group28[384];
struct Step{
 uint16_t id2,raw,q;
 int16_t x[8];
};
static_assert(sizeof(Step)==22);
struct Chunk{
 const Step*r=nullptr;int n=0,prefix=0,m=0;
};
struct Samples{
 vector<vector<Step>> series;
 vector<Chunk> chunks;
 void load(string part){
  auto meta=files(part);series.resize(meta.size());vector<vector<Chunk>> cs(meta.size());vector<string> report(meta.size());
  #pragma omp parallel for num_threads(2)schedule(dynamic)
  for(int i=0;i<meta.size();i++){
   auto&m=meta[i];Source d(m,part);Reference v;v.init(d);
   auto&dst=series[i];dst.reserve(m.n);int begin=0,frame=-1;
   auto close=[&](){for(int j=begin;j<(int)dst.size();j+=L)cs[i].push_back({dst.data()+j,min(L,int(dst.size())-j),min(j-begin,Warm),m.id});begin=dst.size();};
   auto hash=d.visit(v,[&](Reference&u,const Event&e,const Side&s,int f,int q,int y){
    if(f!=frame){close();frame=f;}
    if(e.role==37)return;
    auto&z=dst.emplace_back();Input x;
    x.set(e.u,u.amount,u.secondary,e.extra.quality,e.lw,e.lh,e.depth,e.phase,e.mode,e.plane,e.skip,e.merge);
    z.id2=2*(u.token&511)+y;z.raw=e.u;z.q=q;memcpy(z.x,x.x,16);
   });
   close();assert(dst.size()==m.n);ostringstream o;o<<m.id<<','<<hash<<','<<dst.size()<<','<<cs[i].size()<<'\n';report[i]=o.str();
  }
  string a="i,digest,n,tiles\n";long long n=0;
  for(int i=0;i<meta.size();i++){chunks.insert(chunks.end(),cs[i].begin(),cs[i].end());a+=report[i];n+=series[i].size();}
  send28("dynamic_"+part,a);cerr<<part<<" events "<<n<<" tiles "<<chunks.size()<<endl;
 }
};
struct alignas(32) Params {
 float r[16],a[2][16],b[2][16],k[2][16],obs[8];
};
static_assert(sizeof(Params)==120*4);
using Net=std::array<Params,384>;
struct alignas(32) Hidden{float v[16];};
struct Workspace{Hidden pre[L+1];float error[L];};
struct alignas(64) Gauge{
 double ce=0,dist=0,den=0;long long n=0;
};
inline float sum8(__m256 v){
 auto x=_mm_add_ps(_mm256_castps256_ps128(v),_mm256_extractf128_ps(v,1));
 x=_mm_add_ps(x,_mm_movehl_ps(x,x));x=_mm_add_ss(x,_mm_shuffle_ps(x,x,1));
 return _mm_cvtss_f32(x);
}
inline __m256 feature(const Step&z){
 return _mm256_mul_ps(_mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(_mm_loadu_si128((const __m128i*)z.x))),_mm256_set1_ps(1.f/64));
}
template<int drive>inline float push(const Step&s){
 if constexpr(drive==1)return s.x[1]/64.f;
 if constexpr(drive==2)return s.x[3]/128.f;
 if constexpr(drive==3)return (s.x[1]+s.x[2])/128.f;
 if constexpr(drive==4)return s.x[4]/32.f;
 return 0;
}
template<int drive,bool train>inline void batch(const Net&net,Net&g,const Chunk&chunk,Workspace&tmp,float real,Gauge&loss){
 auto*r=chunk.r;int n=chunk.n;auto zero=_mm256_setzero_ps();
 auto h0=zero,h1=zero;
 const auto mn=_mm256_set1_ps(-24),mx=_mm256_set1_ps(24);
 for(int i=-chunk.prefix;i<n;i++){
  const Step&z=r[i];auto&v=net[group28[z.id2>>1]];int y=z.id2&1;
  if(i>=0){
   if constexpr(train){_mm256_store_ps(tmp.pre[i].v,h0);_mm256_store_ps(tmp.pre[i].v+8,h1);}
   auto dot=_mm256_fmadd_ps(h1,_mm256_load_ps(v.r+8),_mm256_mul_ps(h0,_mm256_load_ps(v.r)));
   dot=_mm256_fmadd_ps(feature(z),_mm256_load_ps(v.obs),dot);
   float base=prior[z.raw]+z.x[1]*float(M_LN2/64.);
   float out=base+sum8(dot);
   float p=1.f/(1.f+expf(-std::clamp(out,-16.f,16.f)));
   float q=(z.q+.5f)/512;
   if constexpr(train)tmp.error[i]=(q-p)+real*(y-q);
   else{
    double a=std::clamp(double(p),1.e-8,1.-1.e-8);
    loss.ce+=log(y?a:1-a)-double(prior[z.raw])*y+log1p(exp(double(prior[z.raw])));
    loss.dist+=q*log(q/a)+(1.-q)*log((1.-q)/(1.-a));
    loss.den+=price[z.raw][y]*M_LN2;loss.n++;
   }
  }
  auto next=[&](__m256 h,int k){
   auto b=_mm256_load_ps(v.b[y]+k);
   if constexpr(drive)b=_mm256_fmadd_ps(_mm256_load_ps(v.k[y]+k),_mm256_set1_ps(push<drive>(z)),b);
   return _mm256_max_ps(mn,_mm256_min_ps(mx,_mm256_fmadd_ps(h,_mm256_load_ps(v.a[y]+k),b)));
  };
  h0=next(h0,0);h1=next(h1,8);
 }
 if constexpr(train){
  _mm256_store_ps(tmp.pre[n].v,h0);_mm256_store_ps(tmp.pre[n].v+8,h1);
  auto f0=zero,f1=zero;
  for(int i=n;i-->0;){
   const Step&z=r[i];int y=z.id2&1;int group=group28[z.id2>>1];
   auto&v=net[group];auto&o=g[group];
   auto err=_mm256_set1_ps(tmp.error[i]);
   auto inc=[](float*v,__m256 a,__m256 b){_mm256_store_ps(v,_mm256_fmadd_ps(a,b,_mm256_load_ps(v)));};
   inc(o.obs,err,feature(z));
   auto rev=[&](__m256 future,int j){
    auto h=_mm256_load_ps(tmp.pre[i].v+j);auto q=_mm256_load_ps(tmp.pre[i+1].v+j);
    future=_mm256_and_ps(future,_mm256_and_ps(_mm256_cmp_ps(mn,q,_CMP_LT_OQ),_mm256_cmp_ps(q,mx,_CMP_LT_OQ)));
    inc(o.r+j,h,err);inc(o.a[y]+j,h,future);
    _mm256_store_ps(o.b[y]+j,_mm256_add_ps(_mm256_load_ps(o.b[y]+j),future));
    if constexpr(drive)inc(o.k[y]+j,_mm256_set1_ps(push<drive>(z)),future);
    return _mm256_fmadd_ps(_mm256_load_ps(v.a[y]+j),future,_mm256_mul_ps(_mm256_load_ps(v.r+j),err));
   };
   f0=rev(f0,0);f1=rev(f1,8);
  }
 }
}
}
