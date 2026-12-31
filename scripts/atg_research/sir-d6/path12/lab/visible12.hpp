#pragma once
#include <cstdint>
#include <stdexcept>
namespace stage2{
struct Signs12{
 struct Slot{uint8_t x,y,m;};
 Slot pending[16]{};
 int i=0,n=0,group=0;
 bool first=false;
 void begin(int inter,bool late){
  if(i!=n)throw std::runtime_error("unread sign coordinates");
  i=n=0;first=true;group=inter+(late?2:0);
 }
 void push(int x,int y,int m){
  if(i==n)i=n=0;
  if(n>=16||x<0||x>=128||y<0||y>=128||m<=0)throw std::runtime_error("bad sign coordinate");
  pending[n++]={uint8_t(x),uint8_t(y),uint8_t(m>1?2:1)};
 }
 template<class P>void feed(P&p){
  if(i>=n)throw std::runtime_error("no sign coordinate");
  const Slot&v=pending[i++];p.selectSlot(v.x,v.y,v.m,group,first);first=false;
 }
};
inline Signs12 sign12;
}
