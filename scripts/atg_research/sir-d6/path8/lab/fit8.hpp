#pragma once
#include "blend8.hpp"
#include "direction8.hpp"
namespace path8{
struct Mixed{
 Selection plan{};variation::Pack sign[Roles]{};
 Slow st[2048]{};int shift=0,location[6]{},count=0,scale[6]{};
 int h=0,d=0,limit=0;
 int calls=0,contr=0,cyc=0,clipped=0,total=0;
 void setup(int profile){
  ifstream f("path8/work/projections.bin",ios::binary);f.seekg(sizeof plan*profile);
  f.read((char*)&plan,sizeof plan);assert(f);
  ifstream g("path8/work/directions.bin",ios::binary);g.read((char*)sign,sizeof sign);assert(g);
  for(auto&r:plan.row)for(int j=0;j<r.count;j++){
   int w=r.gate[j].layout;int n=w==6?1:slots(w);
   limit=max(limit,n+r.gate[j].off);
  }
  assert(limit<=2048);
 }
 void reset(){fill_n(st,limit,Slow{});d=h=count=shift=0;}
 inline int read(const Atom&a,const Event&e,const Side&s,int tag,bool rep,int,int){
  if(rep)return shift;
  int t=target(a,tag,true);auto&r=plan.row[t];count=r.count;d=h=0;int v=0;
  for(int j=0;j<count;j++){
   const auto&u=r.gate[j];int index=u.off,weight=16;
   if(u.layout==6){
    weight=sign[t].d[u.k-22].sign(a,e);contr++;cyc+=u.k>=26;
   }else index+=compact(get8(a,u.k,e),u.layout);
   scale[j]=weight;location[j]=index;
   v+=fix3::roundi(st[index].value()*weight,4)*u.weight;
  }
  calls+=count;total++;
  return shift=clamp(fix3::roundi(v,8),-24,24);
 }
 inline void write(int,int r,int y,bool live){
  if(!count)return;
  int p=r==512?512:2*r+1;
  d+=1024*y-p;h+=p*(1024-p);
  if(live)return;
  int adjusted=d+fix3::roundi(11LL*h*shift,18);
  for(int j=0;j<count;j++){
   auto&b=st[location[j]];b.put(fix3::roundi(adjusted*scale[j],4),0);clipped+=abs(int(b.v))==32767;
  }
 }
};
}
