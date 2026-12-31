#pragma once
#include "cluster.hpp"
namespace node5 {
struct Pool{
 vector<uint8_t> column[Q];vector<float> g,h,r;vector<int>ids;
 void init(int n){for(auto&c:column)c.reserve(n);g.reserve(n);h.reserve(n);ids.reserve(n);}
 void push(const Atom5&v,const Touch&t){for(int i=0;i<Q;i++)column[i].push_back(v.key[i]);g.push_back(t.g);h.push_back(t.h);ids.push_back(v.id);}
};
inline void intake(string part,Pool*p){
 int cap=part=="train"?700000:220000;
 for(int u=0;u<U5;u++)p[u].init(cap);
 for(auto&m:files(part)){
  List x;x.read(m);size_t index=0;
  for(auto&v:x.blocks){
   for(int j=0;j<v.n;j++){auto&t=x.items.at(index++);p[t.task].push(v,t);}
  }
  assert(x.items.size()==index);
 }
}
struct Curve{
 float w[Q][32]{};
 void apply(const Pool&z,vector<float>&pred,int left=0,int right=Q)const{
  pred.assign(z.g.size(),0.f);
  for(int j=left;j<right;j++){
   auto&a=z.column[j];auto&v=w[j];for(size_t k=0;k<a.size();k++)pred[k]+=v[a[k]];
  }
 }
};
struct Metrics{double h=0,g=0;int n=0;};
inline void report5(const Pool&z,ostream&output,int task,string method,const vector<float>&pred){
 Metrics mm[140]{};
 for(size_t k=0;k<z.g.size();k++){
  auto&v=mm[z.ids[k]];
  double p=clamp(pred[k],-.75f,.75f);
  v.n++;v.g+=z.g[k]*p;v.h+=z.h[k]*p*p;
 }
 for(int id=0;id<140;id++)if(mm[id].n){
  auto&v=mm[id];output<<task<<','<<method<<','<<id<<','<<v.n<<','<<v.g<<','<<v.h<<','<<(v.g-.5*v.h)/log(2.)<<'\n';
 }
}
}
