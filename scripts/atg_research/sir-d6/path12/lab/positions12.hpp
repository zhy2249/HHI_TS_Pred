#pragma once
#include "phase12.hpp"
namespace positions12{
using namespace marks;
struct Row{
 uint8_t x,y,m,code;
 bool start()const{return code&4;}
 int slot()const{return code&3;}
 template<class M>void feed(M&u)const{u.selectSlot(x,y,m,slot(),start());}
};
struct Prepared{
 std::vector<Row>v;
 std::vector<uint32_t>count;
 void load12(const std::string&file,const Input&x,const Extra&s){
  std::ifstream in(file,std::ios::binary|std::ios::ate);if(!in||in.tellg()<0)throw std::runtime_error("missing sign capture");
  size_t n=size_t(in.tellg());if(n%16||n/16>x.n)throw std::runtime_error("invalid sign capture");
  std::vector<Code>raw(n/16);in.seekg(0);if(n)in.read((char*)raw.data(),n);assert(in);
  v.clear();count.clear();v.reserve(raw.size());int last=0;uint32_t prev=0;
  for(size_t i=0;i<x.n;i++){
   auto&b=s[i];auto&e=x[i];if(b.flag&32){count.push_back(uint32_t(v.size()));prev=0;}
   if(e.role==37&&(b.line==4648||b.line==4160)){
    assert(v.size()<raw.size());auto&t=raw[v.size()];
    if(t.tu!=prev)assert(t.tu>prev&&t.first());
    assert(t.position()==last&&t.position()<t.count()&&t.a()>=1&&t.sign()==e.y&&t.inside()==(b.line==4160));
    last=(last+1)%t.count();
    v.push_back(Row{uint8_t(t.x()),uint8_t(t.y()),uint8_t(std::min(2,t.a())),uint8_t((t.tu==prev?0:4)+2*t.inside()+t.inter())});
    prev=t.tu;
   }
  }
  assert(!last&&v.size()==raw.size());count.push_back(uint32_t(v.size()));
 }
};
}
