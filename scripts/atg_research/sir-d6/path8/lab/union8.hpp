#pragma once
#include "blend8.hpp"
namespace path8{
struct Union8 {
 Selection choice{};Slow st[8192];
 const U*arr=nullptr;
 int idx[6]{},n=0,bias=0,total=0,h=0,limit=0;
 int visit=0,count=0,clip=0,loads=0,old=0;
 void setup(int mode){
  ifstream f("path8/work/unified8.bin",ios::binary);f.seekg(sizeof(choice)*mode);
  f.read((char*)&choice,sizeof(choice));assert(f);
  for(auto&r:choice.row)for(int i=0;i<r.count;i++){
   auto&t=r.gate[i];limit=max(limit,int(t.off)+slots(t.layout));
  }
  assert(limit<=8192);
 }
 void reset(){fill_n(st,limit,Slow{});n=bias=total=h=0;}
 inline int read(const Atom&a,const Event&e,const Side&s,int tag,bool rep,int,int){
  if(rep)return bias;
  int y=target(a,tag,true);auto&row=choice.row[y];n=0;total=h=0;int v=0;
  visit++;
  for(int i=0;i<row.count;i++){
   auto&c=row.gate[i];int k=c.k;
   int q=k>=22?arr[k-22]:get8(a,k,e);
   loads++;if(q==255)continue;
   assert(q<64);
   int j=c.off+compact(q,c.layout);v+=c.weight*st[j].value();idx[n++]=j;old+=k>=22;
  }
  count+=n;
  return bias=clamp(fix3::roundi(v,8),-24,24);
 }
 inline void write(int,int q,int y,bool live){
  if(!n)return;
  int p=q==512?512:2*q+1;
  total+=1024*y-p;h+=p*(1024-p);
  if(live)return;
  total+=fix3::roundi(11LL*h*bias,18);
  for(int i=0;i<n;i++){auto&r=st[idx[i]];r.put(total,0);clip+=abs(int(r.v))==32767;}
 }
};
}
