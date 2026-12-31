#pragma once
#include "dynamics.hpp"
#include "engine8.hpp"
namespace path8 {
struct Gate8{uint8_t k,layout;int16_t weight;uint16_t off;};
struct Portfolio{uint16_t count=0;Gate8 gate[6];};
static_assert(sizeof(Portfolio)==38);
struct Selection{Portfolio row[50];};
template<class Storage,int Bound=16384>struct Blend {
 Selection plan;
 Storage st[Bound];
 int ptr[6]{};int sum=0,mass=0,shift=0,count=0,limit=0,level=0,amp=256;
 int touches=0,nodes=0,clips=0;
 void setup(int id,int boost){
  amp=boost;ifstream f("path8/work/plans8.bin",ios::binary);f.seekg(sizeof(plan)*id);
  f.read((char*)&plan,sizeof(plan));assert(f);
  for(const auto&r:plan.row){
   assert(r.count<=6);
   for(int k=0;k<r.count;k++){auto&u=r.gate[k];assert(u.k<Key&&u.layout<6);limit=max(limit,u.off+slots(u.layout));}
  }
  assert(limit<=Bound);
 }
 void reset(){fill_n(st,limit,Storage{});shift=sum=mass=count=0;}
 int read(const Atom&a,const Event&e,const Side&,int tag,bool repeated,int,int){
  if(repeated)return shift;
  int t=target(a,tag,true);
  const auto&r=plan.row[t];count=r.count;int v=0;
  for(int j=0;j<count;j++){
   auto&u=r.gate[j];int ix=u.off+compact(get8(a,u.k,e),u.layout);
   ptr[j]=ix;v+=u.weight*st[ix].value();
  }
  sum=mass=0;touches+=count;nodes++;
  int p=fix3::roundi(int64_t(v)*amp,16);clips+=abs(p)>24;
  return shift=clamp(p,-24,24);
 }
 void write(int,int q,int y,bool live){
  int p=q==512?512:2*q+1;
  sum+=innovation(q,y);
  if constexpr (!is_same_v<Storage,Slow>&&!is_same_v<Storage,Short>)mass+=p*(1024-p);
  if(!live)for(int j=0;j<count;j++)st[ptr[j]].put(sum,mass);
 }
};
}
