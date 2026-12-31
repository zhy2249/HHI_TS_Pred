#pragma once
#include "joint29.hpp"
namespace pace {
using namespace pull29;
struct Point {
 int16_t h[8],s,c;
 int8_t t[4];
 uint16_t raw;uint8_t bit,role;
 float l;
 int init(const Event&e,const step28::Chain<8,true>&state,int w,int diff){
  memcpy(h,state.h,16);
  s=w;c=diff;raw=e.u;t[0]=int(e.extra.quality)-32;t[1]=(int(e.lw)+e.lh-8)*8;t[2]=(int(e.lw)-e.lh)*8;t[3]=(int(e.depth)-3)*16;
  bit=e.y;role=e.role;
  auto&v=lite.get(e.c);
  for(int i=0;i<8;i++)h[i]=(h[i]+4)>>3;
  int j=64*s;for(int i=0;i<8;i++)j+=h[i]*v.w[i];
  j+=64*v.correction[0]+w*v.correction[1]+diff*v.correction[2]+((e.u>>1)-128)*v.correction[3];
  for(int i=0;i<4;i++)j+=t[i]*v.correction[4+i];
  l=prior[raw]+j*float(M_LN2/4096.);
  return j;
 }
 template<int j>inline __m128i x()const{
  if constexpr(j==0)return _mm_setr_epi16(64,s,c,(raw>>1)-128,int(t[0]),int(t[1]),int(t[2]),int(t[3]));
  else return _mm_loadu_si128((const __m128i*)h);
 }
};
static_assert(sizeof(Point)==32);
template<class Fn>inline void visit(const Meta&m,const string&part,Fn fn){
 ::Input input(m);run16::Tape tape;tape.load(".",m,input,"path16/work/keys/"+pad(m.id));
 step28::Chain<8,true>state;int last=-1;
 for(int j=0;j<input.n;j++){
  auto&e=input[j];bool reset=e.seq!=last;
  if(reset){last=e.seq;state.reset();}
  if(e.role==37){fn(e,nullptr,0,512,reset);continue;}
  int g=st2::family[e.c];auto&u=maps[g*4+prior16::task(g,e.role)];
  auto*p=(prior16::obtain[g]?tape.data->extra:tape.data->kept).v.data()+tape.offset[j];int s=0,c=0;
  for(int v=0;v<u.n;v++)if(p[v]!=255){
   int k=u.idx[v];int val=u.add[v]+u.mul[v]*base.w[k][p[v]];s+=val;c+=u.sign[v]*val;
  }
  s=clamp(s,-192,192);c=clamp(c,-192,192);
  Point q;int score=q.init(e,state,s,c);
  auto&v=lite.get(e.c);int b=state.predict(v,e.u,s,c,e.extra.quality,e.lw,e.lh,e.depth);state.apply(v,e.y,s);
  assert(b==step28::row(e.u,score));fn(e,&q,score,b,reset);
 }
}
struct View{Point*p;int n;};
struct Stream{
 vector<Point> data;
 array<vector<View>,37> token;
 void populate(const Meta&m){
  int count[37]{};vector<int>pos;
  {::Input v(m);for(int j=0;j<v.n;j++)if(v[j].role<37)count[v[j].role]++;}
  int n=0;for(int i:count){pos.push_back(n);n+=i;}
  data.resize(n);assert(n==m.n);auto begin=pos;
  auto close=[&](){for(int j=0;j<37;j++)if(pos[j]>begin[j]){
   token[j].push_back({data.data()+begin[j],pos[j]-begin[j]});begin[j]=pos[j];
  }};
  uint64_t digest=0;
  visit(m,"train",[&](const Event&e,const Point*q,int score,int old,bool reset){
   if(reset)close();if(q)data[pos[q->role]++]=*q;
   digest=digest*11400714819323198485ULL+old;
  });
  close();n=0;for(int j=0;j<37;j++){n+=count[j];assert(pos[j]==n);}
  ifstream f("path29/tables/front_train.csv");string line;getline(f,line);bool seen=false;
  while(getline(f,line)){
   istringstream in(line);string a;getline(in,a,',');if(stoi(a)!=m.id)continue;
   for(int i=0;i<4;i++)getline(in,a,',');
   assert(stoull(a)==digest);seen=true;break;
  }assert(seen);
 }
};
constexpr int M=16;
struct alignas(32) Vector{
 float x[16]{};
 __m256 at(int j)const{return _mm256_load_ps(x+j*8);}
 void put(int j,__m256 v){_mm256_store_ps(x+j*8,v);}
};
struct Gain{Vector decay,learn;};
struct Delta{Gain g;double loss=0;int n=0;};
struct Pair{Vector input,state;float err;};
struct Workspace{vector<Pair> tmp;};
inline float smooth(float v){return 1.f/(1.f+expf(-clamp(v,-18.f,18.f)));}
inline __m256 unpack(__m128i x){return _mm256_mul_ps(_mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(x)),_mm256_set1_ps(1.f/64));}
inline void fit(const View&chunk,const Gain&goal,Delta&delta,Workspace&work,bool feedback){
 int n=chunk.n;delta.n+=n;
 if(work.tmp.size()<n)work.tmp.resize(n);
 auto a=goal.decay.at(0),b=goal.decay.at(1),c=goal.learn.at(0),d=goal.learn.at(1);
 auto lo=_mm256_set1_ps(-1.38625f),hi=_mm256_set1_ps(1.38625f);
 auto clip=[&](__m256 q){return _mm256_min_ps(hi,_mm256_max_ps(lo,q));};
 auto s=_mm256_setzero_ps(),t=s;
 for(int i=0;i<n;i++){
  auto&p=chunk.p[i];auto&f=work.tmp[i];auto x=unpack(p.x<0>()),z=unpack(p.x<1>());
  f.state.put(0,s);f.state.put(1,t);f.input.put(0,x);f.input.put(1,z);
  float l=p.l+sum8(_mm256_fmadd_ps(s,x,_mm256_mul_ps(t,z)));float pred=smooth(l);f.err=p.bit-pred;
  auto e=_mm256_set1_ps(f.err);
  s=clip(_mm256_fmadd_ps(a,s,_mm256_mul_ps(_mm256_mul_ps(e,x),c)));
  t=clip(_mm256_fmadd_ps(b,t,_mm256_mul_ps(_mm256_mul_ps(e,z),d)));
 }
 auto active=[&](__m256 w){return _mm256_and_ps(_mm256_cmp_ps(w,lo,_CMP_GT_OQ),_mm256_cmp_ps(w,hi,_CMP_LT_OQ));};
 auto g=_mm256_setzero_ps(),k=g;
 for(int i=n;i-->0;){
  auto&f=work.tmp[i];g=_mm256_and_ps(g,active(s));k=_mm256_and_ps(k,active(t));
  s=f.state.at(0);t=f.state.at(1);
  auto x=f.input.at(0),z=f.input.at(1),ex=_mm256_mul_ps(g,x),ez=_mm256_mul_ps(k,z);
  float e=f.err;
  auto r=_mm256_set1_ps(e);
  auto&u=delta.g;
  add(u.decay.x,s,g);add(u.decay.x+8,t,k);add(u.learn.x,r,ex);add(u.learn.x+8,r,ez);
  if(feedback)r=_mm256_set1_ps(e-abs(e)*(1.f-abs(e))*sum8(_mm256_fmadd_ps(c,ex,_mm256_mul_ps(d,ez))));
  g=_mm256_fmadd_ps(r,x,_mm256_mul_ps(a,g));k=_mm256_fmadd_ps(r,z,_mm256_mul_ps(b,k));
 }
}
struct alignas(32) Plan{int16_t memory[16],sensitivity[16];};
static_assert(sizeof(Plan)==64);
}
