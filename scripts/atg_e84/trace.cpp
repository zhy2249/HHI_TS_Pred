#define JVET_BJUT_ATG_E83 1
// Decision-law CPU diagnostic only. The native decoder is benchmarked separately.
#include <cstdint>
#include <vector>
#include <cstdio>
#include <cstring>
#include <stdexcept>
#include <fstream>
#include <chrono>
#include <iostream>
#include <iomanip>
#include "Atg83Direct.h"
struct Event { uint16_t c,st,v; uint8_t lps,y; };
struct Record {
  AtgPath::View a;
  Atg83::Evidence e;
  uint16_t c,st;
  uint8_t y,last,m; uint32_t ep;
};
static_assert(sizeof(Event)==8 && sizeof(AtgPath::View)==88 && sizeof(Atg83::Evidence)==148);
static std::vector<Record> data;
static void load(const std::string &prefix) {
  std::ifstream bits(prefix+".ev",std::ios::binary),views(prefix+".view",std::ios::binary),aux(prefix+".extra",std::ios::binary);
  Event v;
  Record z{};
  std::vector<Record> frame;
  while(bits.read((char*)&v,sizeof(v))){
    if (v.c==65535)continue;
    if (v.c==65534){z.ep++;z.last=((z.last<<1)|v.y)&7;continue;}
    if (!views.read((char*)&z.a,sizeof(z.a)) || !aux.read((char*)&z.e,sizeof(z.e)))throw std::runtime_error("view");
    z.c=v.c; z.st=v.st>>6; z.y=v.y; z.m=frame.empty();
    frame.push_back(z);z.last=z.ep=0;
  }
  if (frame.empty())throw std::runtime_error(prefix);
  data.insert(data.end(),frame.begin(),frame.end());
}
#if defined(LABELED)
#include "hintdump.h"
#endif
__attribute__((noinline)) uint64_t trial(){
  AtgPath::State p{};
  uint64_t hash=0;
  for(auto &z:data){
    if(z.m){p.mode=5;p.start();}
    p.a=z.a;p.evidence=z.e;p.epWord=z.last;p.epN=z.ep;
    const unsigned c=z.c,r=z.st,g=Atg82::families[c];
    Atg83Direct::Pending pending;
    const unsigned v=Atg83Direct::row83(p,c,r,g,pending);
    pending.finish(z.y);
    Atg82::push(p,c,r,z.y,g);
    hash=hash*1099511628211ULL+v;
  }
  return hash;
}
int main(int argc,char**argv){
  int rep=std::stoi(argv[1]),nf=std::stoi(argv[2]);
  for(int i=3;i<argc;++i)for(int n=0;n<nf;++n)load(std::string(argv[i])+"/"+std::to_string(n));
  using C=std::chrono::steady_clock;
  for(int i=0;i<rep;++i){
    auto before=C::now();
    const auto sig=trial();
    double t=std::chrono::duration<double,std::nano>(C::now()-before).count();
    printf("%d,%zu,%llu,%.3f\n",i,data.size(),(unsigned long long)sig,t/data.size());
  }
#if defined(LABELED)
  dump();
#endif
}
