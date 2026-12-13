// Exhaust every integer score in the static range and every native row.
// The oracle uses scaled distances to the two neighbouring integer rows.
#include "TsPrefixScore.h"
#include <cassert>
#include <cstdio>
#include <cstdlib>

int main()
{
  constexpr int64_t one = INT64_C(8589934592);
  unsigned long long count=0;
  for (int s=-15*1023; s<=15*1023; ++s)
  {
    for (unsigned row=0; row<512; ++row)
    {
      const int j=int(row);
      for (unsigned b=0; b<2; ++b)
        assert(TsPrefixScore::observe(s,row,b)==s+int(b)*1024-2*j-1);
      const int64_t delta=-INT64_C(1350)*s*(2*j+1)*(1023-2*j);
      const int64_t y=j*one+delta;
      const int q=int(TsPrefixScore::project(row,s,false));
      const int mid=int(TsPrefixScore::project(row,s,true));
      assert(q>=0 && q<512 && mid>=0 && mid<512);
      const int64_t err=y-one*q;
      if (q>0) assert(err>=-one/2);
      if (q<511) assert(err<=one/2);
      if (std::abs(err)==one/2) assert((delta>0 && err<0) || (delta<0 && err>0));
      assert(2*mid>=q+j && 2*mid<=q+j+1);
      ++count;
    }
  }
  std::printf("rows_and_scores=%llu\n",count);
}
