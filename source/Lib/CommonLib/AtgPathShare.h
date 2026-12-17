#pragma once
#include <cstdint>
#include <algorithm>

// Fixed-decision mixture of independent *integer* arithmetic experts. Caller supplies
// the three pre-bin row indices on each regular event. No observation enters choose().
namespace AtgPath
{
struct Share
{
  static constexpr unsigned W = 1 << 18;
  struct Weights { uint64_t w[3] = { W/8, W/8, 3*W/4 }; } group[20];
  unsigned v[3] = {510,510,510}, lo[3]{}, mps[3]{};
  uint64_t part[3]{}, mass[3]{}, one=0, all=0;
  // Common denominator (sum of weights) * v0*v1*v2. Positive weights sum to
  // at most W+2. Even W*(W+2)*510^3 + (W+2)*510^3 fits in uint64_t.
  static_assert(uint64_t(W+1)*(W+2)*510*510*510 < UINT64_MAX / 2);
  unsigned choose(unsigned g, unsigned width, const unsigned *r)
  {
    one=all=0;
    for (unsigned i=0;i<3;++i)
    {
      lo[i]=1+((v[i]*std::min(r[i],511-r[i]))>>9);
      mps[i]=r[i]>>8;
      const uint64_t t=group[g].w[i]*v[(i+1)%3]*v[(i+2)%3];
      part[i]=t*v[i];
      mass[i]=t*(mps[i]?v[i]-lo[i]:lo[i]);
      one+=mass[i];all+=part[i];
    }
    const unsigned k=std::clamp(unsigned((width*one+all/2)/all),1u,width-1);
    const unsigned small=std::min(k,width-k);
    const unsigned row=((small-1)*512+width-1)/width;
    return (k*2>width || (k*2==width && mps[2]))?511-row:row;
  }
  void terminationZero()
  {
    for (unsigned &x : v) { x -= 2; x <<= unsigned(x < 256); }
  }
  void align() { for (unsigned &x : v) x=256; }
  void observe(unsigned g, unsigned y)
  {
    const uint64_t total=y?one:all-one;
    for (unsigned i=0;i<3;++i)
    {
      const uint64_t a=y?mass[i]:part[i]-mass[i];
      group[g].w[i]=(W*a+total-1)/total;
      unsigned u=mps[i]==y?v[i]-lo[i]:lo[i];
      const unsigned n = mps[i]==y ? unsigned(u<256) :
                         u<8 ? 6 : u<16 ? 5 : u<32 ? 4 : u<64 ? 3 : u<128 ? 2 : 1;
      v[i]=u<<n;
    }
  }
};
} // namespace AtgPath
