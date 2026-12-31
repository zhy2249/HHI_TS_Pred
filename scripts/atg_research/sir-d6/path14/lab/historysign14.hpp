#pragma once
#include "history14.hpp"
#include "lag12.hpp"
#include "priors12.hpp"
namespace extension12{
using namespace lagpulse;
template<bool Tiny,int Flags=0>struct Predictor: pulse11::Decoder<Tiny,Flags>{
 using Parent=pulse11::Decoder<Tiny,Flags>;
 Model12<Tiny?4:6,Tiny?8:9> signedKernel;
 bool writing=false,ready=false;
 Input12 pending{};
 void reset(){
  Parent::reset();signedKernel.grid.age=0;std::memset(signedKernel.grid.row,0,sizeof signedKernel.grid.row);
  writing=ready=false;
 }
 void selectSlot(int x,int y,int mag,int type,bool first){
  if(first)signedKernel.reset();
  if(ready||x<0||x>=128||y<0||y>=128||mag<1||type<0||type>3)throw std::runtime_error("illegal direct sign metadata");
  pending={uint8_t(x),uint8_t(y),uint8_t(std::min(mag,2)),uint8_t(type)};ready=true;
 }
 inline int query(const Event&e,const Side&s){
  int q=Parent::query(e,s);writing=this->word.pass();
  if(!writing)return q;
  if(!ready||q!=512)throw std::runtime_error("missing position for a direct sign");
  ready=false;
  return signedKernel.predict(pending,Tiny?prior4:prior6);
 }
 inline void commit(int y){
  Parent::commit(y);
  if(writing)signedKernel.commit(y);
 }
};
using Large=Predictor<false>;
using Light=Predictor<true>;
}
