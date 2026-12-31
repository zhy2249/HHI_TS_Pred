#pragma once
#include "lift.hpp"
template<bool Lite>struct Online {
 Lift<Lite> net;
 State state{};
 fix3::Bank<Lite?10:38> bank{};
 fix3::Read last{};
 __m256i feed{};
 Atom word{};
 int row=512;
 unsigned role=0;
 void reset(){bank.reset();state.reset();word={};feed=_mm256_setzero_si256();row=512;role=0;last={};}
 void load(const string&dir,uint64_t expected=0){
  string name=dir+(Lite?"/Profile4.param":"/Profile8.param");
  auto &model=net;model.mode=4;
  ifstream f(name,ios::binary);uint64_t check=0;
  auto get=[&](void*ptr,size_t n){
    f.read((char*)ptr,n);if(!f)throw runtime_error("incomplete model");
    for(size_t k=0;k<n;k++)check=check*65599+static_cast<U*>(ptr)[k];
  };
  get(&model.weights,sizeof model.weights);get(model.code,sizeof model.code);
  if(f.peek()!=EOF||(expected&&check!=expected))throw runtime_error("profile mismatch");
  reset();
 }
 inline int query(const Event&e,const Side&z){
  role=e.role;word.set(e,z);
  if(word.pass())return row=512;
  int tick=net.query(state,word,feed);
  last=fix3::project(bank.target(role),role==37?512:e.u,word.r,tick);
  return row=code3(word.r,last.step);
 }
 inline void commit(int y){
  if(word.pass())return;
  fix3::observe(bank.target(role),last,row,y);
  net.write(state,word,feed,y);
 }
};

