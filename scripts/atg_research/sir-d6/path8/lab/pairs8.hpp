#pragma once
#include "route8.hpp"
#include "invoice.hpp"
namespace split8{
using namespace path8;
using namespace path7;
constexpr int K=21,Pairs=K*(K-1)/2;
struct Row{
 int tag;
 int value[K];
 int g=0,h=0,n=0;
 void reset(){g=h=n=0;}
 void start(const Event&e,const Side&s){
  Atom a{};a.set(e,s);
  if(a.pass()){tag=-1;return;}
  tag=target(a,task7(e,s),true);
  if(tag==49&&a.group!=31)a.key[11]=pack(7,s.val[12]);
  for(int j=0;j<K;j++)value[j]=get8(a,j,e);
 }
 bool add(int r,int y,const Side&s){
  int p=pm(r);n++;
  g+=1024*y-p;h+=p*(1024-p);return tag!=49||!y||s.val[12]==7;
 }
};
template<bool blank=false,class Op>void visit(const Meta&m,Op&op){
 Input x(m);Extra side(m);auto q=get7<fee8::Word>("path8/work/"+to_string(m.id)+".w",x.n);
 if constexpr(blank){auto v=get7<uint16_t>("path8/work/"+to_string(m.id)+".plain",x.n);for(size_t h=0;h<x.n;h++)q[h].q=v[h];}
 Row d{};
 for(size_t i=0;i<x.n;i++){
  auto&e=x[i];auto&z=side[i];if(z.flag&32){assert(!d.n);op.reset();}
  if(!d.n){d.start(e,z);if(d.tag<0)continue;op.query(d);}
  op.charge(d,e,q[i].q);
  if(d.add(q[i].q,e.y,z)){op.send(d);d.reset();}
 }
 assert(!d.n);
}
struct Count{
 double g=0,h=0;
 void add(const Row&b){g+=b.g/1024.;h+=b.h/1048576.;}
};
struct Bits{U f[Roles][K];};
struct Screen{
 Count bins[Roles][K][64]{};
 void reset(){}
 void query(const Row&b){}
 void charge(const Row&,const Event&,int){}
 void send(const Row&b){for(int i=0;i<K;i++)bins[b.tag][i][b.value[i]].add(b);}
};
struct Graph{
 Count pairs[Roles][Pairs][4]{};
 Bits bits;
 void reset(){}
 void query(const Row&){}
 void charge(const Row&,const Event&,int){}
 void send(const Row&b){
  int z[K];for(int i=0;i<K;i++)z[i]=(b.value[i]>>bits.f[b.tag][i])&1;
  int t=0;auto*p=pairs[b.tag];
  for(int i=0;i<K;i++)for(int j=i+1;j<K;j++)p[t++][2*z[i]+z[j]].add(b);
 }
};
}
