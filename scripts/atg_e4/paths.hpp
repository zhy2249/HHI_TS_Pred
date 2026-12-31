#pragma once
#include <algorithm>
#include <cmath>
#include <array>
#include <cstdint>
#include <fstream>
#include <stdexcept>
#include <string>
#include <vector>
namespace e4 {
using U=uint32_t;
using W=uint64_t;
constexpr unsigned C=1362;
constexpr unsigned EP=65534,END=65535;
struct Raw{uint16_t ctx,state,range;uint8_t lps,x;};
static_assert(sizeof(Raw)==8);
struct Seq{std::string name; int set;int frames;};
inline std::vector<Seq> catalog(const std::string& root){
  std::vector<Seq> out;
  std::ifstream f(root+"/split.txt");
  Seq s;
  while (f>>s.name>>s.set>>s.frames) out.push_back(s);
  if(out.empty())throw std::runtime_error("missing catalog");
  return out;
}
template<class Job>void frames(const std::string& root,const Seq& s,Job job){
  for(int i=0;i<s.frames;i++){
    auto key=root+"/windows/"+s.name+"/"+std::to_string(i);
    std::ifstream f(key+".ev",std::ios::binary|std::ios::ate);
    if(!f || f.tellg()<=0 || f.tellg()%8!=0)throw std::runtime_error(key);
    std::vector<Raw> obs(f.tellg()/8);
    f.seekg(0); f.read((char*)obs.data(),obs.size()*8);
    if(!f || obs.back().ctx!=END||obs.back().x!=1)throw std::runtime_error(key);
    std::ifstream b(key+".rbsp",std::ios::binary|std::ios::ate);
    if(!b)throw std::runtime_error(key);
    job(obs,i,W(b.tellg())*8);
  }
}
inline double probability(int row) {return (row+.5)/512;}
inline int oddsRow(int row,int a){
  double p=probability(row);
  double z=std::exp2(a/16.);
  return std::clamp(int(512*(p*z/(1+p*(z-1)))),0,511);
}
}
