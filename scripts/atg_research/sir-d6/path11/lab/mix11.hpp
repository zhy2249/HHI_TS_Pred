#pragma once
#include "basis11.hpp"
#include "view9.hpp"
namespace mix11{
using namespace future9;using namespace edge7;
constexpr int T11=49,F11=32;
template<int N>struct Template11{
 float f[N];
 template<class Model>inline void get(Model&p,const Event&e,int r,int m){
  alignas(32)int v[8];
  _mm256_store_si256((__m256i*)v,p.split);
  float a=e.role!=37?prior[e.u]:0.f,b=e.role!=37?prior[e.r]:0.f;
  f[0]=1.f;f[1]=a*.5f;f[2]=2.f*(b-a);f[3]=p.stage/12.f;
  f[4]=(m&2)?0:p.filter.shift/6.f;f[5]=(m&1)?0:(p.last.step-p.stage)/4.f;
  f[6]=(m&8)?0:float(p.edge.read(p.t,p.map))*.25f;f[7]=4.f*(prior[r]-prior[p.row]);
  for(int i=0;i<8;i++)f[8+i]=v[i]/32768.f;
  alignas(32)int16_t u[16];_mm256_store_si256((__m256i*)u,p.xvec);
  for(int i=0;i<16;i++)f[16+i]=u[i]/512.f;
  for(int i=0;i<N;i++)f[i]=clamp(f[i],-3.f,3.f);
 }
};
struct Old11{uint16_t row,mid;int8_t a,b,c,d;};
inline vector<Old11> baseline(int i,size_t n){return get7<Old11>("path11/work/"+to_string(i)+".rec",n);}
template<class Model,class Func>void run11(Model&p,const Meta&m,int off,Func&call){
 Input x(m);Extra side(m);auto old=baseline(m.id,x.n);auto nodes=node5::readnode(node5::nnfile(m.id));
 size_t n=0;int frames=0;p.ablation=off;
 Template11<F11> f{};
 for(size_t j=0;j<x.n;j++){
  const Side&a=side[j];auto e=x[j];int truth=e.y;e.y^=1;
  if(a.flag&32){p.reset();frames++;call.reset();}
  if(n<nodes.size()&&nodes[n].at==j)p.begin(nodes[n++]);
  int r=p.query(e,a);int base=old[j].row;if(!off)assert(r==base);
  if(!p.word.pass()){
   f.get(p,e,r,off);call.add(p.t,e,signed(truth),r,base,f);
  }else assert(r==base&&base==512);
  p.commit(truth);
 }
 assert(frames==m.frames&&n==nodes.size()&&!p.hist.ongoing);
}
}
