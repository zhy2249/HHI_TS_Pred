#pragma once
#include "body7.hpp"
namespace edge7{
// Pay: 0 baseline, 1 terminal, 2 fused. Rule: 0 count, 1 absolute sum, 2 raw.
template<int Pay,int Rule,bool Cascade,bool Direct,bool Track>
struct Fusion: Body{
 Map map;Storage edge;int16_t sums[1362]{};int t=0,record=0;int width=0;
 void reset(){
  Body::reset();edge.reset(width);fill_n(sums,1362,0);
 }
 void load(const string&root,int stride,uint64_t fold=0,uint64_t stamp=0){
  net.load(root+"/path6/work",fold);map.load(root,stamp);width=stride;reset();
 }
 void begin(const Spot&s){Body::begin(s);edge.begin<Rule>(s,map);}
 int query(const Event&e,const Side&s){
  t=e.role==37?37+epkind(s.line):e.role;
  int inc=(Pay==0||(!Direct&&t>=37&&t<39))?0:edge.read(t,map);
  int q=Body::query(e,s,Pay==2?inc:0);
  if(Pay==2&&word.pass()&&inc)q=rmap(512,inc);
  int r=q;
  if(e.role!=37){
   auto&v=sums[e.c];int w=v,k=min(q,511-q),cap=min(24,(k+3)>>2);
   if(Track){
    r=q-clamp(fix3::roundi(w,9+max(0,7-len(k))),-cap,cap);
    v=clamp(w+fix3::roundi((r-e.u)*1024-w,10),-32767,32767);
   }
  }
  record=r;
  if(Pay==1&&inc)r=rmap(r,inc);
  if(Cascade)record=r;
  return r;
 }
 void commit(int y){
  Body::commit(y);
  edge.push<Rule>(t,record,y);
 }
};
}
