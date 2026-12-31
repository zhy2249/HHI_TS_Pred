#pragma once
#include "address4.hpp"
#include "options.hpp"
namespace a4x{
template<int N>struct Arc{
 int16_t val[N]{};
 int at=-1,lag=0,sum=0;
 bool open=false;
 void reset(){fill_n(val,N,0);at=-1;sum=lag=0;open=false;}
 inline int forecast(const Atom&a,const Plan4&v){
  if(open)return lag;
  auto&c=v.rule[region(a)];at=-1;sum=0;
  if(c.id<0)return lag=0;
  at=c.off+key4(value(a,c.id),c.layout);
  assert(at>=0&&at<N);
  return lag=pulse4(val[at],c.shift);
 }
 inline void update(const Atom&a,int stage,int q,int y){
  if(at<0)return;
  sum+=innovation(q,y);
  if(a.kind==1&&y&&stage<7){open=true;return;}
  val[at]=push4(val[at],sum);open=false;
 }
};
struct Block4{
 const char*name;
 const Plan4& def;
 int mode=38;
 int skip=0;
};
struct Link{
 fix3::Bank<38> root;Arc<512> path;
 double diff[49]{},delta[49]{};
 int change[49]{},events[49]{},commits[49]{};
 uint64_t digest=0;
 int pick(int k,const Block4&v){
  return v.mode==10?fix3::sections[k]:k;
 }
 void reset(){root.reset();path.reset();}
 inline void test(const Block4&v,const Atom&a,int role,int tag,int u,int tick,int ref){
  int y=a.y;
  int r=pick(role,v),g=region(a);
  assert(!a.pass());
  if(path.open)assert(a.kind==1&&tag>0);
  auto&z=root.b[r];auto read=fix3::project(z,u,a.r,tick);
  int shift=path.forecast(a,v.def);
  if(v.skip==1&&tag<0)shift=0;
  if(v.skip==2&&tag>=0)shift=0;
  if(v.skip==3&&a.kind==2)shift=0;
  int row=code3(a.r,read.step+shift);
  fix3::observe(z,read,row,y);
  if(path.at>=0){
   path.update(a,tag,row,y);commits[g]+=!path.open;
  }
  digest=digest*11400714819323198485ULL+row;
  diff[g]+=price[ref][y]-price[row][y];delta[g]+=price[u][y]-price[row][y];events[g]++;change[g]+=row!=ref;
 }
};
}
