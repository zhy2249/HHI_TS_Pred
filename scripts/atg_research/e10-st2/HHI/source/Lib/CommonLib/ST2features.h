#pragma once
#include <cstdint>
#include <algorithm>
#include "ST2snapshot.h"
namespace st2 {
constexpr int DIM=100, Trees=18, Depth=5, Bins=4096;
constexpr unsigned owner(unsigned i){return i<2?0:i<34?1:i<58?2:i<84?4:8;}
inline unsigned widthClass(unsigned x){return x ? 32-__builtin_clz(x):0;}
struct Vector {uint16_t x[DIM];};
template<class Map>inline unsigned materialise(Vector& v,const Snapshot& s,const Map& fam,uint64_t history,unsigned last,unsigned tick,unsigned c,unsigned r,unsigned mask){
 auto *z=v.x;z[0]=c;z[1]=r;
 unsigned active=0;
 if(mask&1){
  unsigned word=0;
  for(int j=0;j<4;j++){
   const unsigned t=uint16_t(history>>(j*16)),id=t>>1;
   auto p=z+2+6*j;
   p[0]=t;p[1]=id;p[2]=t?1+(t&1):0;p[3]=t?1+fam[id-1]:0;
   p[4]=t?1+(t&1)+2*(id==c+1):0;p[5]=t?(1362+id-c):0;
   word=word*2+(t&1);
  }
  z[26]=last;z[27]=last+512-r;z[28]=word;z[29]=widthClass(tick);
  z[30]=z[5]*21+z[11];z[31]=z[5]==fam[c]+1;z[32]=z[11]==fam[c]+1;
  z[33]=(z[2]>>1)==(z[8]>>1);
  if(tick)active|=1;
 }
 if(mask&2){
  std::copy_n(s.sp,24,z+34);
  if(s.sp[23])active|=2;
 }
 if(mask&4){
  std::copy_n(s.path,21,z+58);
  const unsigned w=z[62],h=z[63];
  z[79]=w+h;z[80]=w+32-h;z[81]=__builtin_popcount(unsigned(z[69]));
  z[82]=z[58]*4+z[61];z[83]=z[59]*16+z[58];
  if(z[58]||z[59]||z[77])active|=4;
 }
 if(mask&8){
  std::copy_n(s.fr,16,z+84);
  // A zero spectrum on an available edge is meaningful.
  if(s.sp[23])active|=8;
 }
 return active;
}
struct Node {
 uint16_t cut;
 uint8_t key; // feature (0..99), bit 7 denotes an equality test, 255 is terminal
 uint8_t jump; // relative right child or signed leaf plus 128
};
static_assert(sizeof(Node)==4);
template<bool Count>inline int score(const Node *p,const int n,const Vector&x,unsigned&checks){
 int d=0;
 for(int j=0;j<n;j++){
  const Node *q=p+1;
  for(;q->key!=255;){
   unsigned val=x.x[q->key&127];
   bool yes=(q->key&128)?val==q->cut:val<=q->cut;
   q+=yes?1:q->jump;
   if constexpr(Count)checks++;
  }
  d+=int(q->jump)-128;p+=p->jump;
 }
 return d;
}
}
