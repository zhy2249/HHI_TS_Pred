#include "Contexts.h"
#include <iostream>
#include <stdexcept>
int main()
{
  // Compare both successor states in both lanes with the original HHI code.
  uint64_t n=0;
  for(unsigned y=0;y<2;++y)
    for(unsigned rate=0;rate<16;++rate)
      for(unsigned offset=0;offset<16;++offset)
        for(unsigned s=0;s<32768;++s)
        {
          BinProbModel_Std a;
          a.setState({uint16_t(s),uint16_t(32767-s)});
          a.setWinSizes(uint8_t(17*rate));
          a.setAdaptRateOffset(uint8_t(17*offset),y);
          BinProbModel_Std b=a;
          a.update(y);b.updatePath(y);
          if(a.getState()!=b.getState() || a.getStateUsed()!=b.getStateUsed())
            throw std::runtime_error("state mismatch");
          ++n;
        }
  std::cout << n << " transitions match\n";
  unsigned pairs=0;
  for(unsigned width=64;width<=510;++width)
    for(unsigned r=0;r<512;++r)
    {
      unsigned lps=1+((width*std::min(r,511-r))>>9),upper=width-lps,s=upper<<7;
      for(unsigned value:{0u,s-1,s,(width<<7)-1})
      {
        unsigned pick=value>=s,mask=0u-pick;
        unsigned real=upper^((upper^lps)&mask),remainder=value-(s&mask);
        unsigned ref=value<s?upper:lps;
        unsigned expect=value<s?value:value-s;
        if(real!=ref||expect!=remainder||((r>>8)^pick)!=(value<s?r>>8:1-(r>>8)))
          throw std::runtime_error("partition mismatch");
        ++pairs;
      }
    }
  std::cout<<pairs<<" boundary cases match\n";
}
