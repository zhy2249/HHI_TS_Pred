#pragma once
#include "signals17.hpp"
#include <omp.h>
namespace learn17{
using namespace studio17;
struct Control{
 int16_t ix[16],w[2][16];
};
struct Plan{Control c[49];};
inline Plan readPlan(string code,int k){
 ifstream f("path17/work/trial_"+code+".int",ios::binary);
 assert(f);f.seekg(long(k)*sizeof(Plan));Plan q{};f.read((char*)&q,sizeof q);assert(f);return q;
}
struct R{
 int8_t v[16];uint16_t raw,ref;
};
static_assert(sizeof(R)==20);
struct Span{uint32_t start,size;};
struct Set{
 unique_ptr<R[]> items;
 vector<Span> seq[49];
 uint32_t n=0;
 template<int F>void capture(const Plan&p){
  auto files0=files("train");assert(files0.size()==77);
  vector<uint32_t>offset;size_t bound=0;
  for(auto&m:files0){offset.push_back(uint32_t(bound));bound+=m.n+m.ep;}
  assert(bound<120000000);items=make_unique<R[]>(bound);
  int m0=files0.size();vector<array<vector<Span>,49>>sections(m0);
  vector<string>txt(m0);
  #pragma omp parallel for schedule(dynamic) num_threads(2)
  for(int j=0;j<m0;j++){
   auto&m=files0[j];Study d(m,"train");explore17::Arc<true,F>u;u.prepare(".");
   int past=0;vector<R>temp[49];uint32_t off=offset[j];double cost=0;
   auto end=[&](){
    for(int t=0;t<49;t++){
     auto&v=temp[t];
     if(!v.empty()){
      sections[j][t].push_back({off,uint32_t(v.size())});
      std::copy(v.begin(),v.end(),items.get()+off);
      off+=v.size();v.clear();
     }
    }
   };
   auto h=d.visit(u,[&](auto&z,const Event&e,const Side&,int frame,int q,int y){
    cost+=price[q][y];if(z.writing)return;
    if(frame!=past){end();past=frame;}
    int16_t v[W];features(z,e,v);
    auto&r=temp[z.t].emplace_back();
    for(int j=0;j<16;j++)r.v[j]=v[p.c[z.t].ix[j]];
    r.raw=uint16_t(q+1024*y);r.ref=z.record;
   });end();assert(off<=offset[j]+d.x.n);
   ostringstream s;s<<m.id<<','<<off-offset[j]<<','<<setprecision(16)<<cost<<','<<h<<'\n';txt[j]=s.str();
   if(j%10==0)cerr<<"collect "<<F<<' '<<j<<' '<<omp_get_wtime()<<endl;
  }
  for(auto&f:sections)for(int t=0;t<49;t++)for(auto&v:f[t]){seq[t].push_back(v);n+=v.size;}
  assert(n==89401447);
  string s="i,active,bits,hash\n";for(auto&q:txt)s+=q;
  save17("loop_train"+to_string(F),s);
 }
};
}
