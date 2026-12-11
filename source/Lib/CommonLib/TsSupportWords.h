#pragma once
#include <cstdint>
#include <vector>
namespace TsSupportWords
{
inline uint64_t low(unsigned bits)
{
  return bits==64?~UINT64_C(0):(UINT64_C(1)<<bits)-1;
}
inline unsigned population(uint64_t value)
{
  // Portable parallel bit count; optimizing compilers can use a native popcnt.
  value-=(value>>1)&UINT64_C(0x5555555555555555);
  value=(value&UINT64_C(0x3333333333333333))+((value>>2)&UINT64_C(0x3333333333333333));
  value=(value+(value>>4))&UINT64_C(0x0f0f0f0f0f0f0f0f);
  return unsigned((value*UINT64_C(0x0101010101010101))>>56);
}
template<class F> inline void visit(unsigned stride,unsigned x,unsigned y,unsigned X,unsigned Y,F use)
{
  if(x>=X || y>=Y)return;
  const unsigned first=x/64,last=(X-1)/64;
  const uint64_t left=~low(x%64),right=low((X-1)%64+1);
  if(first==last){
    const uint64_t mask=left&right;
    for(unsigned row=y;row<Y;++row)use(row*stride+first,mask);
    return;
  }
  for(unsigned row=y;row<Y;++row){
    const unsigned base=row*stride;
    use(base+first,left);
    for(unsigned j=first+1;j<last;++j)use(base+j,~UINT64_C(0));
    use(base+last,right);
  }
}
inline void mark(std::vector<uint64_t> &bits,unsigned stride,unsigned x,unsigned y,unsigned X,unsigned Y)
{
  visit(stride,x,y,X,Y,[&](unsigned i,uint64_t mask){bits[i]|=mask;});
}
inline unsigned count(const std::vector<uint64_t> &bits,unsigned stride,unsigned x,unsigned y,unsigned X,unsigned Y)
{
  unsigned n=0;
  visit(stride,x,y,X,Y,[&](unsigned i,uint64_t mask){n+=population(bits[i]&mask);});
  return n;
}
}
