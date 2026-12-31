#pragma once
#include <cstdint>
#include <algorithm>
namespace Atg83
{
// Regularized Bernoulli score in units of 1/1024; cached in 1/16 log2 odds units.
struct Cell
{
  int sum=0, info=0;
  int delta=0;
  unsigned count=0;
  void add(unsigned q,unsigned y)
  {
    int mean=2*int(q)+1;
    sum+=1024*int(y)-mean;
    info+=(mean*(1024-mean)+512)>>10;
    if(!(++count & 7))
    {
      const int denom=32768+info;
      delta=std::clamp((23*sum+(sum>=0?denom/2:-denom/2))/denom,-16,16);
      if(info>=131072 || count>=4096)
      {
        info/=2;sum/=2;count=0;
      }
    }
  }
};
struct Calibration
{
  Cell channel[4][3]{};
  unsigned i=0,j=0,q=0;
  int before(unsigned family,unsigned base,unsigned prior,unsigned row,unsigned mode)
  {
    i=family==10?1:family==13?2:family==12?3:family==0?0:4;
    if(!mode || i==4 || (mode==1 && (i==0||i==3))) { i=4;return 0; }
    j=(mode>=2 && (i==0||i==3)) || mode==3 ? unsigned(prior>base)+2*unsigned(prior<base) : 0;
    q=row;
    return channel[i][j].delta;
  }
  void commit(unsigned y) { if(i<4)channel[i][j].add(q,y); }
};
} // namespace Atg83
