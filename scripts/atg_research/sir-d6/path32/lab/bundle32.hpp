#pragma once
#include "cost28.hpp"
#include "wire30.hpp"
#include "plain31.hpp"
#include "state31.hpp"
namespace kernel32 {
using namespace quick28;
inline std::string dir="path32/work/";
using Reader=united30::Reader<4,4,false>;
inline Reader root;
inline void init(){
 setup();root.load("path30/work/Slim30.bin",4232266631994003532ULL);
}
struct alignas(4) Event32 {
 int16_t obs[8];
 int32_t low;
 uint16_t raw;
 uint8_t y,role;
 uint8_t bucket[8];
 void set(const Event&e,const Side&s,int sum,int side,Reader::Model&state,const single31::Prior&history){
  y=e.y;role=e.role;raw=e.u;
  obs[0]=64;obs[1]=sum;obs[2]=side;obs[3]=(e.u>>1)-128;
  obs[4]=int(e.extra.quality)-32;obs[5]=8*(int(e.lw)+e.lh-8);
  obs[6]=8*(int(e.lw)-e.lh);obs[7]=16*(int(e.depth)-3);
  bool active=plain31::coeff(e.c);
  delta30::Key k{};
  if(active){
   auto*t=s.val;
   k.coefficient(t[2],t[3],t[6],t[7],t[8],t[12],t[14],t[15]);
  }else k.coding(e.extra.sp,e.extra.occupied,e.extra.fr,e.extra.legal);
  assert((which(e)>=0)==active);
  auto F=root.book.template read<0>(k);auto&v=root.fixed.get(e.c);
  auto z=_mm_srai_epi16(_mm_add_epi16(_mm_add_epi16(state.h.h[0],F),_mm_set1_epi16(4)),3);
  auto rw=root.readout[role];auto load8=state.h.read8;
  auto dynR=_mm_mulhrs_epi16(load8(rw.u),_mm_set1_epi16(int(obs[3])*256));
  auto dynS=_mm_mulhrs_epi16(_mm_slli_epi16(load8(rw.v),2),_mm_set1_epi16(sum*128));
  auto r=_mm_add_epi16(load8(v.w),_mm_add_epi16(dynS,dynR));
  auto local=_mm_madd_epi16(load8(v.correction),_mm_loadu_si128((const __m128i*)obs));
  low=64*sum+step28::dot(_mm_add_epi32(_mm_madd_epi16(z,r),local));
  single31::Field a;a.build(e,s,history);
  for(int j=0;j<4;j++){
   bucket[j]=a.v[j==0?17:j==1?19:j==2?14:23];assert(bucket[j]<16);
   bucket[4+j]=k.v[j];assert(bucket[4+j]<128);
  }
  Reader::Model::Temporary t;
  int q=state.predict(t,role,root,e.c,k,e.u,sum,side,e.extra.quality,e.lw,e.lh,e.depth);
  assert(q==int(step28::row(e.u,low)));
  state.commit(t,role,v,e.y,sum);state.live[role].d[0]=_mm_setzero_si128();
 }
 inline __m256 x()const{
  return _mm256_mul_ps(_mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(_mm_loadu_si128((const __m128i*)obs))),_mm256_set1_ps(1.f/64));
 }
 inline float offset()const{return prior[raw]+low*float(M_LN2/4096.);}
};
static_assert(sizeof(Event32)==32);
template<class Fn>void visit(const Meta&m,const string&part,Fn call){
 Source d(m,part);Reader::Model state;single31::Prior history;int frame=-1;
 for(int j=0;j<d.x.n;j++){
  const Event&e=d.x[j];bool head=e.seq!=frame;
  if(head){frame=e.seq;state.reset();history.reset();}
  if(e.role==37){call(e,nullptr,head);continue;}
  Event32 item;item.set(e,d.s[j],d.score[j],d.signedSum[j],state,history);
  call(e,&item,head);history.append(e.c,e.u,e.y);
 }
}
struct Span{const Event32*p;int n;};
struct Series{
 vector<Event32>samples;
 vector<Span> frames[37];
 void load(const Meta&m){
  vector<int>count(37,0);
  {::Input x(m);for(int j=0;j<x.n;j++)if(x[j].role!=37)count[x[j].role]++;}
  samples.resize(m.n);int sz=0;vector<int>pos;
  for(auto n:count){pos.push_back(sz);sz+=n;}assert(sz==m.n);
  auto beg=pos;
  auto close=[&](){for(int k=0;k<37;k++)if(beg[k]<pos[k]){
   frames[k].push_back({samples.data()+beg[k],pos[k]-beg[k]});beg[k]=pos[k];
  }};
  visit(m,"train",[&](const Event&e,const Event32*a,bool first){
   if(first)close();if(a)samples[pos[e.role]++]=*a;
  });
  close();sz=0;for(int j=0;j<37;j++){sz+=count[j];assert(pos[j]==sz);}
 }
};
constexpr int M=12;
struct alignas(32) Gain{float k[16]{};};
struct Tune {int axes=8,cells=0,src=0,reduce=0;bool cut=false;};
inline int select32(const Event32&z,const Tune&u,int j){
 const int b=z.bucket[j+u.src];
 if(u.reduce==0)return b;
 if(u.reduce==1)return b>>2;
 if(u.reduce==2)return ((b>>2)^b)&3;
 if(u.reduce==3)return b>>3;
 if(u.reduce==4)return (b^(b>>2)^(b>>4))&15;
 return b;
}
struct Gradient {
 Gain sum{};int n=0;
 void accumulate(const Span&ss,const Tune&opt,const Gain&rate,std::vector<float>&stash){
  float active[4][128]{};
  auto w=_mm256_setzero_ps(),k=_mm256_load_ps(rate.k);
  stash.resize(ss.n);n+=ss.n;
  for(int i=0;i<ss.n;i++){
   auto&p=ss.p[i];float l=p.offset()+sum8(_mm256_mul_ps(w,p.x()));
   for(int j=0;j<opt.cells;j++)l+=active[j][select32(p,opt,j)];
   float y=1.f/(1.f+expf(-std::clamp(l,-16.f,16.f)));float e=stash[i]=p.y-y;
   w=_mm256_fmadd_ps(_mm256_mul_ps(k,p.x()),_mm256_set1_ps(e),w);
   for(int j=0;j<opt.cells;j++)active[j][select32(p,opt,j)]+=rate.k[8+j]*e;
  }
  memset(active,0,sizeof active);w=_mm256_setzero_ps();auto dw=_mm256_load_ps(sum.k);
  for(int i=ss.n;i-->0;){
   auto&p=ss.p[i];const float e=stash[i];
   auto joint=_mm256_mul_ps(w,p.x());
   float r=sum8(_mm256_mul_ps(k,joint));
   dw=_mm256_fmadd_ps(_mm256_set1_ps(e),joint,dw);
   for(int j=0;j<opt.cells;j++){
    float z=active[j][select32(p,opt,j)];
    sum.k[j+8]+=e*z;r+=rate.k[8+j]*z;
   }
   float a=opt.cut?e:e-abs(e)*(1.f-abs(e))*r;
   for(int j=0;j<opt.cells;j++)active[j][select32(p,opt,j)]+=a;
   w=_mm256_fmadd_ps(_mm256_set1_ps(a),p.x(),w);
  }
  _mm256_store_ps(sum.k,dw);
 }
};
}
