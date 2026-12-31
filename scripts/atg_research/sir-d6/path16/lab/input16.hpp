#pragma once
#include "prior16.hpp"
#include "sum16.hpp"
namespace run16{
struct Tape{
 std::unique_ptr<prior16::Keys> data;
 prior16::Teacher t;
 std::vector<uint32_t> offset;
 int8_t model[2][354][64];
 void load(const std::string&root,const Meta&m,const Input&x,const std::string&path){
  t.load(root+"/../sir-d5/meta/teacher.txt");
  for(int j=0;j<2;j++){
   std::ifstream f(root+(j?"/path16/work/Z1.data":"/path16/work/Z4.data"),std::ios::binary);
   f.read((char*)model[j],sizeof model[j]);assert(f&&f.peek()==EOF);
  }
  data=std::make_unique<prior16::Keys>(m.file,path);
  offset.resize(x.n);
  for(size_t j=0;j<x.n;j++){
   if(x[j].role==37)continue;
   int g=st2::family[x[j].c],task=prior16::task(g,x[j].role);
   const U*a=data->next(g);offset[j]=a-(prior16::obtain[g]?data->extra:data->kept).v.data();
   assert(task>=0&&task<4&&prior16::predict(x[j].u,t.sum(g,task,a))==x[j].r);
  }
  assert(data->end());
 }
 inline int score(int slot,size_t i,int g,int r)const{
  auto*a=(prior16::obtain[g]?data->extra:data->kept).v.data()+offset[i];
  int sub=prior16::task(g,r);int s=0;
  for(int u=0;u<prior16::width[g];u++){
   if(a[u]==255)continue;
   int j=t.start[g]+u;
   s+=t.rows[j].bias+t.rows[j].m[sub]*model[slot][j][a[u]];
  }
  return std::clamp(s,-192,192);
 }
 template<bool Lite>inline int predict(fold16::Arc<Lite>&p,Event e,const Side&s,size_t n)const{
  if(e.role!=37){
   p.amount=score(Lite?0:1,n,st2::family[e.c],e.role);
   e.r=prior16::predict(e.u,p.amount);
  }
  return p.query(e,s);
 }
};
}
