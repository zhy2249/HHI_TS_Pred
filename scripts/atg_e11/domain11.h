#pragma once
#include "trace.h"
#include "source11.h"
#include "E101/Evidence.h"
#include "trail.h"
namespace layers {
using Geo=array<uint8_t,80>;
using New=array<uint16_t,128>;
struct Domain{
  vector<Geo> view;
  posterior11::Source stream{};
  e101::Memory p{};
  e101::Trail trail{};
  Domain(string root,const Job&job,int i):view(readall<Geo>(root+"/graph/trace/"+job.key+"/"+to_string(i)+".states")){}
  New lookup(Trace&tr,int j){
    const auto &a=tr.events[j];
    auto old=tr.at;tr.metadata(j);
    if(tr.at!=old)stream.enter();
    auto b=stream.read(a.c,e101::families[a.c],p.tick);
    New z{};copy(b.begin(),b.end(),z.begin());
    if(tr.at){
       const auto &v=view[tr.at-1];
       copy(v.begin(),v.end(),z.begin()+48);
    }
    return z;
  }
  void update(const Point&a){
    if(a.c==65534){ep(a,[&](unsigned x){stream.bypass(x,1);});return;}
    stream.commit(a.c,e101::families[a.c],a.truth,a.r,p.tick);
    trail.see(a.c,a.r,a.truth,p.tick);
    p.observe(a.c,a.r,a.truth);
  }
};
}
