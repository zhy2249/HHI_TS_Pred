#pragma once
#include <cstdint>
#include <algorithm>
#include <cstring>
namespace online32 {
struct Data{
 int16_t v[CAPACITY32];
 int16_t addresses[PENDING32];
 int8_t gains[PENDING32];
 int total,num;
 void reset(){std::memset(this,0,sizeof *this);}
 void begin(){total=num=0;}
 template<int Offset,int Sign,int Gain>inline int read(unsigned j){
  ++total;
  if constexpr(Offset>=0){
   int index=int(j)+Offset;
   addresses[num]=int16_t(index);gains[num++]=int8_t(Sign*(1+Gain));
   return Sign*v[index];
  }
  return 0;
 }
 static inline int signRound(int x,int base){int a=(std::abs(x)+base/2)/base;return x<0?-a:a;}
 inline void commit(int q,int y){
  if(!num)return;
  int e=1024*y-2*q-1;
  int stages=32-__builtin_clz(unsigned(total));
  int z[3];
  for(int j=0;j<3;j++)z[j]=signRound(e,1<<std::max(0,stages-j));
  for(int b=0;b<num;b++){
   int16_t&cell=v[addresses[b]];int g=gains[b];
   int inc=z[std::abs(g)-1];
   int w=cell-signRound(cell,1024)+(g<0?-inc:inc);
   cell=int16_t(std::clamp(w,-32768,32767));
  }
 }
};
inline thread_local Data state{};
}
