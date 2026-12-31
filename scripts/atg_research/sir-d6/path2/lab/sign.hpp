#pragma once
#include "atom.hpp"
namespace sign6 {
struct Group{
 uint32_t poc,x,y,w,h,comp,n,gt,nz,flags,qp,mode;
 bool operator==(const Group&b)const{return !memcmp(this,&b,sizeof b);}
};
struct Feature{uint32_t x,y,idx,deq,t,mx;};
struct Detail{
 Group g;uint32_t edge,reshape,joint,tr;
 Feature a[8];uint32_t costs[256];
};
static_assert(sizeof(Group)==48&&sizeof(Feature)==24&&offsetof(Detail,a)==64);
using Id=array<uint32_t,6>;
inline Id tag(const Group&g){return {g.poc,g.x,g.y,g.w,g.h,g.comp};}
struct Path{
 vector<Group>keys;vector<size_t>map0;vector<uint32_t>dat;
 vector<int>st;int n=0,mismatch=0,pictures=0;
 Path(int k){
  ostringstream ss;ss<<"path2/work/sign/"<<setw(3)<<setfill('0')<<k<<"/";
  auto in=ss.str();ifstream t(in+"keys.raw",ios::binary|ios::ate),f(in+"choice.raw",ios::binary|ios::ate);
  assert(t&&f&&t.tellg()%48==0&&f.tellg()%4==0);
  keys.resize(t.tellg()/48);dat.resize(f.tellg()/4);
  t.seekg(0);f.seekg(0);t.read((char*)keys.data(),48*keys.size());f.read((char*)dat.data(),4*dat.size());assert(t&&f);
  size_t ptr=0;uint32_t frame=~0u;
  while(ptr<dat.size()){
   assert(ptr+16<=dat.size());Group g;memcpy(&g,dat.data()+ptr,48);
   assert(g.n>=1&&g.n<=8&&g.nz>=g.n&&g.gt<=g.n&&g.comp<=2);
   map0.push_back(ptr);
   ptr+=16+6*g.n+(1<<g.n);
  }
  assert(ptr==dat.size()&&map0.size()==keys.size());
  for(size_t i=0;i<keys.size();i++){
    Group g;memcpy(&g,&dat[map0[i]],48);
    if(!(keys[i]==g))mismatch++;
    n+=keys[i].n;st.push_back(n-keys[i].n);
    if(frame!=keys[i].poc){frame=keys[i].poc;pictures++;}
  }
  if(mismatch){
   map<Id,size_t>links;
   for(auto j:map0){
    Group g;memcpy(&g,&dat[j],48);auto r=links.emplace(tag(g),j);assert(r.second);
   }
   for(size_t j=0;j<keys.size();j++){
    auto it=links.find(tag(keys[j]));assert(it!=links.end());
    map0[j]=it->second;
    Group g;memcpy(&g,&dat[map0[j]],48);assert(g==keys[j]);links.erase(it);
   }
   assert(links.empty());
  }
 }
 void get(int k,Detail&v)const{
  auto*n=dat.data()+map0[k];memcpy(&v,n,64+24*keys[k].n);
  memcpy(&v.costs,n+16+6*v.g.n,sizeof(uint32_t)*(1<<v.g.n));assert(v.g==keys[k]);
 }
};
inline int best(const uint32_t*c,int lo,int n){
 int idx=lo;for(int i=lo+1;i<lo+n;i++)if(c[i]<c[idx])idx=i;return idx;
}
}
