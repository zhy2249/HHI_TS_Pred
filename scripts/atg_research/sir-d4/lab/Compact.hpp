#pragma once
// P4 is the LiteOnly control fixed before validation. It needs only the role, raw row, and 567 row.
// Bin values are exclusively arguments of commit(). All rows are 0..511.
#include <algorithm>
#include <cstdint>
#include <stdexcept>
#include <array>
#include <fstream>
#include <vector>
#include <string>
namespace shared4{
struct Link{uint8_t slot,code;};
struct Source{int domain,owner,h;};
struct Circuit{
 std::array<uint8_t,37>direction{};
 std::array<std::array<Link,4>,37>read{};
 std::array<std::vector<int>,37>update;
 std::vector<Source> source;
 static Source desc(int i){
  int age[]={3,7,11};
  if(i>=45&&i<72)return{0,(i-45)/3,age[i%3]};
  if(i<99&&i>=72)return{1,(i-72)/3,age[i%3]};
  if(i>=99&&i<173)return{2,(i-99)/2,age[(i-99)%2]};
  if(i>=173&&i<191)return{3,(i-173)/2,age[(i-173)%2]};
  throw std::runtime_error("unsupported P4 channel");
 }
 explicit Circuit(const std::string&path){
  std::ifstream f(path,std::ios::binary);
  auto get=[&](){int i=f.get();if(i<0)throw std::runtime_error("truncated P4");return i;};
  for(char c:std::string("P4A1"))if(c!=get())throw std::runtime_error("P4 format");
  int slot[207];std::fill_n(slot,207,-1);
  for(auto&v:direction){v=get();if(v>=9)throw std::runtime_error("direction");}
  for(auto&t:read)for(auto&l:t){
   const int i=get(),word=get();Source s=desc(i);
   if(word>=32||word%16>9)throw std::runtime_error("coefficient");
   if(slot[i]<0){slot[i]=int(source.size());source.push_back(s);}
   l=Link{uint8_t(slot[i]),uint8_t(word)};
  }
  if(f.peek()!=std::char_traits<char>::eof())throw std::runtime_error("trailing bytes");
  for(int r=0;r<37;r++)for(int i=0;i<int(source.size());i++){
   const auto&s=source[i];if((s.domain==2?r:direction[r])==s.owner)update[r].push_back(i);
  }
 }
};
struct Registers{
 std::vector<int32_t>state;
 explicit Registers(const Circuit&c):state(c.source.size(),0){}
 void reset(){std::fill(state.begin(),state.end(),0);}
 static int orient(int kind,int u,int q){return kind==1?(q<256?-1:1):kind==3?int(q>u)-int(q<u):1;}
 static int nearest(int v,int shift){int h=1<<(shift-1);return v<0?-((-v+h)>>shift):(v+h)>>shift;}
 int delta(const Circuit&c,int r,int u,int q)const{
  int x=0;
  for(const Link&l:c.read.at(r)){
   int s=orient(c.source[l.slot].domain,u,q)*state[l.slot];
   int a=(l.code>=16?-s:s)*(1<<(l.code%16));x+=a;
  }
  int64_t tmp=14LL*x+128;
  return std::clamp(nearest(int(tmp<0?-((-tmp+255)/256):tmp/256),14),-48,48);
 }
 void commit(const Circuit&c,int r,int u,int q,int y){
  int e=y*1024-2*q-1;
  for(int j:c.update.at(r)){
   auto&s=c.source[j];int v=state[j];
   state[j]=std::clamp(v-nearest(v,s.h)+orient(s.domain,u,q)*e,-65535,65535);
  }
 }
};
}
