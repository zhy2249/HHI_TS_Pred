#pragma once
#include "label28.hpp"
#include "joint29.hpp"
#include "wire30.hpp"
#include "coarse.hpp"
namespace cache34 {
using namespace quick28;
constexpr int F=80,B=32;
struct Addr{
 uint8_t q[F];
 void bind(const node5::Position&p){
  node5::encode(q,p);
  node5::Hint v;v.build(p);memcpy(q+48,v.ix,16);
  auto&a=p.adj;int w=node5::logv(p.w)-1,h=node5::logv(p.h)-1;
  int z=64;
  auto add=[&](int k){assert(k>=0&&k<32);q[z++]=k;};
  auto s=[](int x){return std::clamp(x,0,3);};
  auto l=[](int x){return std::min(node5::logv(x),7);};
  auto pair=[&](int x,int y){return 4*s(x)+s(y);};
  add(16*p.inter+pair((p.qp-78)/5,l(w+h)));
  add(16*p.inter+pair(w-2,h-2));
  add(16*p.inter+pair(l(a[18]),l(a[19])));
  add(16*p.inter+pair(l(a[16]),l(a[17])));
  add(16*p.inter+pair(a[12]/3,a[13]/3));
  add(16*p.inter+pair(a[22]/2,a[23]/2));
  add(16*p.inter+pair(1+w-a[24],1+h-a[27]));
  add(16*p.inter+pair(l(a[8]),l(a[9])));
  add(16*p.inter+pair(a[20]/2,a[21]/2));
  add(16*p.inter+pair((a[0]&7)/2,(a[1]&7)/2));
  add(16*p.inter+pair(l(a[18]+a[19]),l(a[8]+a[9])-1));
  add(16*p.inter+pair((a[22]+a[23])/3,(a[12]+a[13])/4));
  add(16*p.inter+pair((w+h-3)/2,p.depth/2));
  add(16*p.inter+pair((a[14]+a[15])/4,(a[20]+a[21])/4));
  add(16*p.inter+pair((w+h-3)/2,(w-h)+1));
  add(16*p.inter+pair(p.layer,p.channel));
  assert(z==F);
 }
};
constexpr int M=3;
struct alignas(32) Sample {
 float g[2][8],h[8][8];
 inline void add(__m256 x,float a,float b,float v){
  auto push=[&](float*t,__m256 y){_mm256_store_ps(t,_mm256_fmadd_ps(x,y,_mm256_load_ps(t)));};
  push(g[0],_mm256_set1_ps(a));push(g[1],_mm256_set1_ps(b));
  alignas(32)float z[8];_mm256_store_ps(z,_mm256_mul_ps(x,_mm256_set1_ps(v)));
  for(int j=0;j<8;j++)push(h[j],_mm256_set1_ps(z[j]));
 }
};
struct alignas(64) Node{
 Addr a;int n;Sample fam[M];
 void event(const Event&e,const Side&s,int S,int C,int y,int teacher,united30::Wrapper<4,4,false>&model,int q,__m128i prev){
  n++;
  auto&reader=model.weights;auto&v=reader.fixed.get(e.c);
  float p=prior27(q),target=prior27(teacher);
  int raw=e.u,role=e.role;
  delta30::Key keys{};
  if(which(e)>=0){
   auto*t=s.val;keys.coefficient(t[2],t[3],t[6],t[7],t[8],t[12],t[14],t[15]);
  }else keys.coding(e.extra.sp,e.extra.occupied,e.extra.fr,e.extra.legal);
  auto delta=reader.book.read<1>(keys);
  auto z=_mm_srai_epi16(_mm_add_epi16(_mm_add_epi16(prev,delta),_mm_set1_epi16(4)),3);
  auto&t=reader.readout[role];auto get=[](const int8_t*x){return step28::Chain<8,true>::read8(x);};
  auto w=_mm_add_epi16(get(v.w),_mm_add_epi16(_mm_mulhrs_epi16(get(t.u),_mm_set1_epi16(256*((raw>>1)-128))),_mm_mulhrs_epi16(_mm_slli_epi16(get(t.v),2),_mm_set1_epi16(S*128))));
  auto x=_mm_setr_epi16(64,S,C,(raw>>1)-128,int(e.extra.quality)-32,(int(e.lw)+e.lh-8)*8,(int(e.lw)-e.lh)*8,(int(e.depth)-3)*16);
  auto push=[&](int j,__m128i a){auto k=_mm256_mul_ps(_mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(a)),_mm256_set1_ps(1.f/64));fam[j].add(k,y-p,target-p,p*(1-p));};
  push(0,w);push(1,z);push(2,x);
 }
};
}
namespace cache34{
template<class On>void tape(string part,On fun){
 auto items=files(part);vector<string>log(items.size());double t0=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(static,1)
 for(int j=0;j<items.size();j++){
  auto&m=items[j];Source d(m,part);Reference u;u.init(d);
  united30::Wrapper<4,4,0>p;p.weights.load("path30/work/Slim30.bin",4232266631994003532ULL);
  int prev=-1;Measure me;size_t pos=0,cursor=0;int act=0,total=0,rr=0;bool open=false;Node node{};
  auto close=[&](){if(open&&node.n){total+=node.n;act++;fun(m,j,node);}open=false;};
  auto dig=d.visit(u,[&](Reference&r,const Event&e,const Side&s,int f,int c,int y){
   if(f!=prev){if(prev>=0)me.flush();p.reset();close();prev=f;}
   if(cursor<d.nodes.size()&&d.nodes[cursor].at==pos){
    close();auto&pt=d.nodes[cursor++];open=pt.w!=0;
    if(open){node={};node.a.bind(pt);}
   }
   p.amount=r.amount;p.secondary=r.secondary;
   auto h=p.memory.h.h[0];int b=p.query(e,s);p.commit(y);me.post(b,y,f==1,e.role==37);pos++;
   if(e.role==37)return;
   rr++;
   if(open)node.event(e,s,r.amount,r.secondary,y,c,p,b,h);
  });
  me.flush();close();assert(rr==m.n&&cursor==d.nodes.size()&&pos==d.x.n);
  ostringstream ss;ss<<m.id<<','<<dig<<','<<me.digest<<','<<me.total<<','<<cursor<<','<<act<<','<<total<<','<<rr<<'\n';
  log[j]=ss.str();
  if(j%14==0)cerr<<part<<' '<<j<<' '<<omp_get_wtime()-t0<<endl;
 }
 string out="i,teacher,slim,bits,nodes,active,routed,regular\n";
 for(auto&z:log)out+=z;p5::save5("path34/tables/use_"+part+".csv",out.data(),out.size());
}
}
