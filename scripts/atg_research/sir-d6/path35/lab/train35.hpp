#pragma once
#include "joint29.hpp"
#include "path35.hpp"
namespace delta30 {
using namespace quick28;
constexpr int K=160;
const string prefix="path35/work/";
struct Token{
 int16_t s,c;uint16_t u,a;int8_t p[4];uint8_t slot,role;Key key;
 void bind(const Event&e,const Side&r,int sum,int side,int tick,int y){
  slot=pull29::lite.slot[e.c];role=e.role;u=e.u;s=sum;c=side;a=2*tick+y;
  p[0]=int(e.extra.quality)-32;p[1]=(int(e.lw)+e.lh-8)*8;p[2]=(int(e.lw)-e.lh)*8;p[3]=(int(e.depth)-3)*16;
  key.common(e.u,e.lw,e.lh,e.depth,e.phase,e.mode,e.plane,e.extra.quality,e.skip,e.merge,e.extra.route>>4,e.extra.route&7);
  if(which(e)>=0){
   auto*t=r.val;
   assert(t[6]>=1&&t[6]<=16&&t[7]<=3&&t[14]>=t[15]&&t[12]<8);
   key.coefficient(t[2],t[3],t[6],t[7],t[8],t[12],t[14],t[15]);
   batch35::geometric(key,t[2],t[3],t[4],t[5],t[8],t[12],e.extra.quality,e.mode,e.lw,e.lh,e.plane,t[13]);
  }else key.coding(e.extra.sp,e.extra.occupied,e.extra.fr,e.extra.legal);
  for(int j=0;j<components;j++)assert(key.v[j]<Key::width(j));
 }
 __m128i obs()const{return _mm_setr_epi16(64,s,c,(u>>1)-128,p[0],p[1],p[2],p[3]);}
 __m256 feature()const{return _mm256_mul_ps(_mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(obs())),_mm256_set1_ps(1.f/64));}
};
static_assert(sizeof(Token)==24);
struct Tile{const Token*p;int n,before;};
struct Data{
 vector<vector<Token>> samples;
 vector<Tile> tiles;
 void init(){
  auto ls=files("train");double t0=omp_get_wtime();
  vector<vector<Tile>> blocks(ls.size());samples.resize(ls.size());vector<string>log(ls.size());
  #pragma omp parallel for num_threads(2)schedule(dynamic)
  for(int i=0;i<ls.size();i++){
   auto&m=ls[i];Source d(m,"train");Reference u;u.init(d);
   auto&v=samples[i];v.reserve(m.n);int old=-1,begin=0;
   auto close=[&](){for(int k=begin;k<v.size();k+=L)blocks[i].push_back({v.data()+k,min(L,int(v.size())-k),min(Warm,k-begin)});begin=v.size();};
   auto check=d.visit(u,[&](Reference&r,const Event&e,const Side&side,int f,int q,int y){
    if(old!=f){close();old=f;}
    if(e.role!=37)v.emplace_back().bind(e,side,r.amount,r.secondary,q,y);
   });
   close();assert(v.size()==m.n);
   log[i]=to_string(m.id)+","+to_string(check)+","+to_string(v.size())+","+to_string(blocks[i].size())+"\n";
   if(i%12==0)cerr<<"read "<<i<<' '<<omp_get_wtime()-t0<<endl;
  }
  string text="i,digest,n,tiles\n";
  for(int i=0;i<ls.size();i++){text+=log[i];tiles.insert(tiles.end(),blocks[i].begin(),blocks[i].end());}
  ifstream f("path28/tables/dynamic_train.csv");string s((istreambuf_iterator<char>(f)),{});assert(text==s);
  cerr<<"ready "<<tiles.size()<<" "<<omp_get_wtime()-t0<<endl;
 }
};
struct alignas(32) Cell{
 float read[8],decay[8],bias[2][8],drive[8],obs[8],gate[8];
};
struct alignas(32) Emb{float x[8];};
struct alignas(32) Role { float u[8],sum[8],gate[8]; };
struct Matrix{
 Role ext[37]{};
 Cell rec[K]{};Emb z[words]{};
 void init(){
  ifstream in("path28/work/C160x8t1p8_5.nn",ios::binary);
  for(int j=0;j<K;j++){
   Params a;in.read((char*)&a,sizeof a);auto&r=rec[j];
   for(int k=0;k<8;k++){r.read[k]=a.r[k];r.decay[k]=a.a[0][k];r.bias[0][k]=a.b[0][k];r.bias[1][k]=a.b[1][k];r.drive[k]=a.k[0][k];r.obs[k]=a.obs[k];r.gate[k]=a.a[0][k]-1.f;}
  }
  assert(in&&in.peek()==EOF);
 }
};
struct alignas(32) Tape{float h[8],z[8],err;};
static_assert(sizeof(Matrix)==(24*37+K*56+words*8)*4);
template<int mask>inline __m256 assemble(const Matrix&mat,const Key&k){
 __m256 s=_mm256_setzero_ps();
 #pragma GCC unroll 10
 for(int j=0;j<components;j++)if(mask&(1<<j))s=_mm256_add_ps(s,_mm256_load_ps(mat.z[k.id(j)].x));
 return s;
}
template<int mask>inline void deposit(Matrix&mat,const Key&k,__m256 x){
 #pragma GCC unroll 10
 for(int j=0;j<components;j++)if(mask&(1<<j)){
  auto*p=mat.z[k.id(j)].x;_mm256_store_ps(p,_mm256_add_ps(x,_mm256_load_ps(p)));
 }
}
template<int kind,int news,int mask>inline void work(const Tile&t,const Matrix&m,Matrix&g,Tape*temp,float truth){
 auto zero=_mm256_setzero_ps(),unit=_mm256_set1_ps(1),lo=_mm256_set1_ps(-24),hi=_mm256_set1_ps(24);auto h=zero;
 for(int i=-t.before;i<t.n;i++){
  auto&x=t.p[i];auto&v=m.rec[x.slot];auto&b=m.ext[x.role];int y=x.a&1;
  auto f=x.key.v[0]>=64?assemble<mask>(m,x.key):assemble<15>(m,x.key);auto z=_mm256_add_ps(h,f);
  auto level=_mm256_set1_ps(x.s/64.f);
  if(i>=0){
   auto&o=temp[i];_mm256_store_ps(o.h,h);_mm256_store_ps(o.z,z);
   auto w=_mm256_load_ps(v.read);
   if constexpr(news&1)w=_mm256_fmadd_ps(_mm256_load_ps(b.u),_mm256_set1_ps(float((x.u>>1)-128)/128),w);
   if constexpr(news&2)w=_mm256_fmadd_ps(_mm256_load_ps(b.sum),level,w);
   auto dot=_mm256_fmadd_ps(w,z,_mm256_mul_ps(x.feature(),_mm256_load_ps(v.obs)));
   float out=prior[x.u]+x.s*float(M_LN2/64.)+sum8(dot);
   float p=1.f/(1.f+expf(-clamp(out,-16.f,16.f))),q=(((x.a>>1)&511)+.5f)/512;
   o.err=(q-p)+truth*(y-q);
  }
  if(x.a&1024)continue;
  auto u=_mm256_fmadd_ps(_mm256_load_ps(v.drive),level,_mm256_load_ps(v.bias[y]));
  auto a=_mm256_load_ps(v.decay);
  if constexpr(kind==0)h=_mm256_fmadd_ps(a,h,_mm256_fmadd_ps(f,_mm256_load_ps(v.gate),u));
  if constexpr(kind==1)h=_mm256_sub_ps(_mm256_fmadd_ps(a,z,u),f);
  if constexpr(kind==2)h=_mm256_fmadd_ps(_mm256_load_ps(b.gate),f,_mm256_sub_ps(_mm256_fmadd_ps(a,z,u),f));
  if constexpr(kind==3)h=_mm256_fmadd_ps(a,h,u);
  h=_mm256_max_ps(lo,_mm256_min_ps(hi,h));
 }
 _mm256_store_ps(temp[t.n].h,h);
 auto adj=zero;
 for(int i=t.n;i-->0;){
  auto&x=t.p[i];auto&r=m.rec[x.slot];auto&v=g.rec[x.slot];int y=x.a&1;auto&b=m.ext[x.role];auto&d=g.ext[x.role];
  auto nxt=_mm256_load_ps(temp[i+1].h);
  auto pending=adj;
  if(x.a&1024)adj=zero;
  adj=_mm256_and_ps(adj,_mm256_and_ps(_mm256_cmp_ps(lo,nxt,_CMP_LT_OQ),_mm256_cmp_ps(nxt,hi,_CMP_LT_OQ)));
  auto z=_mm256_load_ps(temp[i].z),h0=_mm256_load_ps(temp[i].h);
  auto e=_mm256_set1_ps(temp[i].err);
  pull29::add(v.read,z,e);pull29::add(v.obs,x.feature(),e);
  _mm256_store_ps(v.bias[y],_mm256_add_ps(_mm256_load_ps(v.bias[y]),adj));
  auto level=_mm256_set1_ps(x.s/64.f);
  pull29::add(v.drive,adj,level);auto w=_mm256_load_ps(r.read);
  if constexpr(news&1){
   auto r0=_mm256_set1_ps(float((x.u>>1)-128)/128);
   pull29::add(d.u,z,_mm256_mul_ps(e,r0));w=_mm256_fmadd_ps(_mm256_load_ps(b.u),r0,w);
  }
  if constexpr(news&2){pull29::add(d.sum,z,_mm256_mul_ps(e,level));w=_mm256_fmadd_ps(_mm256_load_ps(b.sum),level,w);}
  auto read=_mm256_mul_ps(e,w);
  auto next=_mm256_fmadd_ps(adj,_mm256_load_ps(r.decay),read);
  auto current=read;
  if constexpr(kind==1||kind==2){current=_mm256_sub_ps(next,adj);pull29::add(v.decay,z,adj);}
  if constexpr(kind==0||kind==3)pull29::add(v.decay,h0,adj);
  if constexpr(kind==0){
   current=_mm256_fmadd_ps(adj,_mm256_load_ps(r.gate),current);pull29::add(v.gate,_mm256_sub_ps(z,h0),adj);
  }
  if constexpr(kind==2){
   current=_mm256_fmadd_ps(adj,_mm256_load_ps(b.gate),current);pull29::add(d.gate,_mm256_sub_ps(z,h0),adj);
  }
  if(x.key.v[0]>=64)deposit<mask>(g,x.key,current);else deposit<15>(g,x.key,current);
  adj=(x.a&1024)?_mm256_add_ps(pending,read):next;
 }
}
}
