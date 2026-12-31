#pragma once
#include "cost28.hpp"
#include "sse28.hpp"
namespace pull29 {
using namespace quick28;
using Model=step28::Table<160,8,true>;
using Cell=Model::Entry;
constexpr int T=354,J=T*64;
struct Def{int mask,step,lo,hi,sign;};
struct Value {int8_t w[T][64];};
inline Value base;
inline Def desc[T];
inline prior16::Teacher priorT;
inline Model lite;
struct Map {int n;int idx[30],sign[30],mul[30],add[30];};
inline Map maps[80];
inline string dir="path29/work/";
inline void load(){
 lite.load("path28/work/Lite28.bin",7783827563618779414ULL);
 priorT.load("../sir-d5/meta/teacher.txt");
 ifstream f(dir+"table.txt");for(auto&z:desc)f>>z.mask>>z.step>>z.lo>>z.hi>>z.sign;assert(f);
 ifstream in("path16/work/Z4.data",ios::binary);in.read((char*)&base,sizeof(base));assert(in&&in.peek()==EOF);
 for(int g=0;g<20;g++)for(int t=0;t<4;t++){
  auto&m=maps[4*g+t];m.n=prior16::width[g];
  for(int a=0;a<m.n;a++){
   int k=priorT.start[g]+a;
   m.idx[a]=k;m.sign[a]=desc[k].sign;m.mul[a]=priorT.rows[k].m[t];m.add[a]=priorT.rows[k].bias;
   for(int b=0;b<64;b++)assert(base.w[k][b]==base.w[k][b&desc[k].mask]);
  }
 }
}
struct Sample{uint32_t offset;uint16_t raw,q;uint8_t group,family;int8_t t[4];};
struct Unit{const Sample *p;const U*keys;int size,before;};
struct Data {
 vector<vector<Sample>> series; vector<vector<U>> keys;
 vector<Unit> work;
 void init(){
  auto ls=files("train");series.resize(ls.size());keys.resize(ls.size());vector<vector<Unit>> splits(ls.size());vector<uint64_t>digest(ls.size());double t0=omp_get_wtime();
  #pragma omp parallel for num_threads(2)schedule(dynamic)
  for(int i=0;i<ls.size();i++){
   auto &m=ls[i];Source d(m,"train");Reference teacher;teacher.init(d);auto&e=series[i];auto&b=keys[i];e.reserve(m.n);
   prior16::Keys keys(m.file,"path16/work/keys/"+pad(m.id));b.reserve(keys.extra.v.size()+keys.kept.v.size());
   int first=0,last=-1,seen=0;
   auto close=[&](){for(int r=first;r<int(e.size());r+=L)splits[i].push_back({e.data()+r,b.data(),min(L,int(e.size())-r),min(r-first,Warm)});first=e.size();};
   digest[i]=d.visit(teacher,[&](Reference&u,const Event&v,const Side&s,int f,int q,int y){
    if(f!=last){close();last=f;}
    if(v.role==37)return;
    int g=st2::family[v.c],label=prior16::task(g,v.role);auto&mp=maps[4*g+label];auto*a=keys.next(g);
    auto&w=e.emplace_back();w.group=lite.slot[v.c];w.raw=v.u;w.q=2*q+y;w.family=4*g+label;
    w.t[0]=int(v.extra.quality)-32;w.t[1]=(int(v.lw)+v.lh-8)*8;w.t[2]=(int(v.lw)-v.lh)*8;w.t[3]=(int(v.depth)-3)*16;
    assert(q>=0&&q<512&&b.size()+mp.n<=b.capacity());
    w.offset=b.size();int sum=0,contrast=0;
    for(int h=0;h<mp.n;h++){
     int k=mp.idx[h];int id=a[h]==255?255:(a[h]&desc[k].mask);b.push_back(id);
     if(id==255)continue;
     int r=mp.add[h]+mp.mul[h]*base.w[k][id];sum+=r;contrast+=r*mp.sign[h];
    }
    assert(clamp(sum,-192,192)==u.amount&&clamp(contrast,-192,192)==u.secondary);
   });
   close();assert(e.size()==m.n&&keys.end());if(i%10==0)cerr<<"load "<<i<<' '<<omp_get_wtime()-t0<<endl;
  }
  long long n=0,b=0;string report="i,digest,n,tiles\n";
  for(int i=0;i<ls.size();i++){
   n+=series[i].size();b+=keys[i].size();work.insert(work.end(),splits[i].begin(),splits[i].end());
   report+=to_string(ls[i].id)+","+to_string(digest[i])+","+to_string(series[i].size())+","+to_string(splits[i].size())+"\n";
  }
  ifstream ref("path28/tables/dynamic_train.csv");string text((istreambuf_iterator<char>(ref)),{});assert(text==report);
  cerr<<"verified "<<ls.size()<<" "<<n<<" keys "<<b<<" bytes "<<b+n*sizeof(Sample)<<" chunks "<<work.size()<<endl;
 }
};
struct alignas(32) UnitP {float r[8],a[8],b[2][8],k[8],v[8];};
struct All {
 using Layout=array<UnitP,160>;
 Layout vec{};
 float w[T][64]{};
 void init(){
  ifstream in("path28/work/C160x8t1p8_5.nn",ios::binary);
  for(auto&v:vec){
   Params z;in.read((char*)&z,sizeof z);
   for(int j=0;j<8;j++){v.r[j]=z.r[j];v.a[j]=z.a[0][j];v.k[j]=z.k[0][j];v.b[0][j]=z.b[0][j];v.b[1][j]=z.b[1][j];v.v[j]=z.obs[j];}
  }
  assert(in&&in.peek()==EOF);
  for(int i=0;i<T;i++)for(int j=0;j<64;j++)w[i][j]=base.w[i][j];
 }
 void pack(Model&m,Value&z){
  m=lite;
  auto b=[](float x){return int8_t(std::clamp<long>(lrint(double(x)*64/M_LN2),-128,127));};
  for(int i=0;i<160;i++)for(int j=0;j<8;j++){
   auto&x=m.items[i];auto&v=vec[i];
   x.w[j]=b(v.r[j]);x.correction[j]=b(v.v[j]);
   x.decay[0][j]=clamp<long>(lrintf(256*v.a[j]),0,255);
   x.drive[0][j]=clamp<long>(lrintf(64*v.k[j]),-128,127);
   for(int y=0;y<2;y++)x.bias[y][j]=clamp<long>(lrintf(32*v.b[y][j]),-128,127);
  }
  for(int i=0;i<T;i++){
   auto&r=desc[i];for(int j=0;j<64;j++)z.w[i][j]=clamp<int>(lrintf((w[i][j&r.mask]-r.lo)/r.step)*r.step+r.lo,r.lo,r.hi);
  }
 }
};
static_assert(sizeof(All)==(160*48+J)*4);
struct alignas(32) Mark{float h[8],obs[8];float err;int pass1,pass2;};
inline __m256 muladd(const float*w,__m256 x,__m256 s){return _mm256_fmadd_ps(_mm256_load_ps(w),x,s);}
inline void add(float *w,__m256 a,__m256 b){_mm256_store_ps(w,_mm256_fmadd_ps(a,b,_mm256_load_ps(w)));}
inline void apply(const All&net,All&grad,const Unit&chunk,Mark*tmp,float truth,bool through){
 auto h=_mm256_setzero_ps(),lo=_mm256_set1_ps(-24),hi=_mm256_set1_ps(24);
 for(int j=-chunk.before;j<chunk.size;j++){
  auto&z=chunk.p[j];int y=z.q&1;auto&v=net.vec[z.group];auto&map=maps[z.family];auto a=chunk.keys+z.offset;
  float s=0,c=0;
  for(int i=0;i<map.n;i++)if(a[i]!=255){
   int k=map.idx[i];float x=map.add[i]+map.mul[i]*net.w[k][a[i]];s+=x;c+=map.sign[i]*x;
  }
  float u=clamp(s,-192.f,192.f)/64;
  if(j>=0){
   auto&trace=tmp[j];_mm256_store_ps(trace.h,h);trace.pass1=abs(s)<192;trace.pass2=abs(c)<192;
   auto obs=_mm256_setr_ps(1,u,clamp(c,-192.f,192.f)/64,float((z.raw>>1)-128)/64,z.t[0]/64.f,z.t[1]/64.f,z.t[2]/64.f,z.t[3]/64.f);
   _mm256_store_ps(trace.obs,obs);
   float predict=prior[z.raw]+u*float(M_LN2)+sum8(muladd(v.v,obs,_mm256_mul_ps(_mm256_load_ps(v.r),h)));
   float p=1.f/(1.f+expf(-clamp(predict,-16.f,16.f))),q=((z.q>>1)+.5f)/512;
   trace.err=(q-p)+truth*(y-q);
  }
  auto update=muladd(v.k,_mm256_set1_ps(u),_mm256_load_ps(v.b[y]));
  h=_mm256_max_ps(lo,_mm256_min_ps(hi,muladd(v.a,h,update)));
 }
 _mm256_store_ps(tmp[chunk.size].h,h);
 auto g=_mm256_setzero_ps();
 for(int j=chunk.size;j-->0;){
  auto&z=chunk.p[j];int y=z.q&1;
  auto&v=net.vec[z.group];auto&d=grad.vec[z.group];
  auto&trace=tmp[j];auto next=_mm256_load_ps(tmp[j+1].h);
  auto past=_mm256_load_ps(trace.h);auto err=_mm256_set1_ps(trace.err);
  g=_mm256_and_ps(g,_mm256_and_ps(_mm256_cmp_ps(lo,next,_CMP_LT_OQ),_mm256_cmp_ps(next,hi,_CMP_LT_OQ)));
  add(d.r,past,err);add(d.a,past,g);add(d.v,_mm256_load_ps(trace.obs),err);
  add(d.k,_mm256_set1_ps(trace.obs[1]),g);
  _mm256_store_ps(d.b[y],_mm256_add_ps(g,_mm256_load_ps(d.b[y])));
  auto&map=maps[z.family];auto a=chunk.keys+z.offset;
  float delay=through?sum8(_mm256_mul_ps(_mm256_load_ps(v.k),g)):0;
  float s=trace.pass1*(trace.err*(float(M_LN2)+v.v[1])+delay)/64;
  float c=trace.pass2*trace.err*v.v[2]/64;
  for(int i=0;i<map.n;i++)if(a[i]!=255)grad.w[map.idx[i]][a[i]]+=map.mul[i]*(s+c*map.sign[i]);
  g=muladd(v.a,g,_mm256_mul_ps(_mm256_load_ps(v.r),err));
 }
}
}
