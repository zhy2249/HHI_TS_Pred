#pragma once
#include "Observation.h"
#include <cstdio>
#include <string>
#include <vector>
namespace E10Probe {
inline std::vector<e10::Point> rows;
inline std::vector<e10::Node> nodes;
inline int frame=0;
inline unsigned prior=~0u;
inline void init(){rows.clear();nodes.clear();prior=~0u;}
inline void ep(unsigned x,unsigned n){
 if(!n)return;
 e10::Point z{};z.c=65534;z.step=uint8_t(n);z.r=uint16_t(x);z.fast=uint16_t(x>>16);
 rows.push_back(z);
}
template<class State,class M> inline void bin(const State&p,unsigned c,const M&m,unsigned y){
 if(prior!=p.a.node){
   e10::Node v{};e10::sample(v.data,p);v.index=unsigned(rows.size());nodes.push_back(v);prior=p.a.node;
 }
 auto z=e10::point(p,c,m);
 z.truth=uint8_t(y);rows.push_back(z);
}
template<class T>inline void save(const std::vector<T>&b,const char *suffix){
 std::string path=std::string(std::getenv("E10_CAPTURE"))+"/"+std::to_string(frame)+suffix;
 FILE*file=std::fopen(path.c_str(),"wb");
 if(!file||std::fwrite(b.data(),sizeof(T),b.size(),file)!=b.size()||std::fclose(file))std::abort();
}
inline void done(){save(rows,".events");save(nodes,".nodes");frame++;init();}
}
