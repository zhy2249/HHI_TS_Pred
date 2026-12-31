#pragma once
#include "events.hpp"
namespace d6 {
using namespace node5;
inline string wordPath(int v,int n){return "path6/work/W"+to_string(v)+"_"+to_string(n)+".dat";}
template<bool Small>struct Path:Node<Small,2>{
 using Root=Node<Small,2>;
 using Root::state;using Root::word;using Root::role;using Root::row;using Root::hist;using Root::net;
 using Root::feed;using Root::same;using Root::bank;using Root::last;using Root::lift;using Root::encodeTick;
 int model=0;
 U reg=0;
 inline void reset(){Root::reset();reg=0;}
 inline int next(const Event&e,const Side&s){
  role=e.role;bool cont=hist.ongoing;
  if(cont){
   assert(which(e)==1&&s.val[12]>0&&s.val[12]<=7);
   word.id=e.c;word.r=e.r;word.group=role;word.band=e.r>>4;
   int d=int(e.r)-e.u;word.grade=min(7,len(abs(d)))+8*(d<0);
   word.key[5]=e.extra.recency;word.key[11]=pack(s.val[7],s.val[12]);
  }else{
   word.set(e,s);if(word.pass())return row=512;
   hist.open(word);
   if(word.kind==1)reg=role==31?min(6,int(e.r)/72):7;
  }
  hist.part=s.val[12];
  if(model>=3&&word.kind==1&&role!=31)word.key[11]=pack(reg,s.val[12]);
  last=fix3::project(bank.target(role),role==37?512:e.u,word.r,encodeTick(cont));
  return row=code3(word.r,last.step+hist.shift);
 }
 inline bool update(int y)const{
  if(word.pass())return false;
  if(!model||model==4||word.kind!=1||!y||hist.part==7)return true;
  return (model==2||model==5)&&role==31;
 }
 inline void commit(int y){
  if(word.pass())return;
  bool publish=update(y);
  hist.finish(row,y);fix3::observe(bank.target(role),last,row,y);
  if(publish)net.write(state,word,feed,y);
 }
 void make(int index){
  model=index;
  ifstream f("path6/work/J16_"+to_string(index)+"_6.bin",ios::binary);
  Model m(2);for(auto&v:m.x)f.read((char*)&v,sizeof(Vec));
  Vec term[96];for(auto&v:term)f.read((char*)&v,sizeof(Vec));
  Vec cells[256];for(auto&v:cells)f.read((char*)&v,sizeof(Vec));assert(f&&f.peek()==EOF);
  for(int j=baseRead;j<baseWrite;j++)for(float&v:m.x[j].z)v*=1.f/.75f;
  IntModel q;q.make(m,Small?4:8,4,true);net.weights.pack(q);
  for(int t=0;t<48;t++)for(int j=0;j<8;j++)for(int k=0;k<16;k++){
   float p=float(2*(j/2)+1)/8,lam=1.f-term[t].z[k]-term[48+t].z[k]*(float(j%2)-p);
   pairValue(net.code,(8*t+j)*16+k,clamp(int(lround(4*lam)),-5,10)+5);
  }
  lift.make(cells);net.mode=4;this->strength=3;
  ofstream w(wordPath(index,Small?4:8),ios::binary);
  w.write((char*)&net.weights,sizeof(net.weights));w.write((char*)net.code,sizeof(net.code));w.write((char*)&lift,sizeof lift);w.close();assert(w);
 }
};
}
