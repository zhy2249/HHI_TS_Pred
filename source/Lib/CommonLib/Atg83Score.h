#pragma once
#include "Atg83Evidence.h"
namespace Atg83
{
// Scores for completed *regular* observations. One tick at a time, no floating point.
struct Credit
{
  int small=0, large=0;
  void add(int x) {
    small+=x-small/32;
    large+=x-large/512;
  }
};
struct Flow
{
  Credit per[20]{}, texture{}, structure{}, residual[3]{};
  int tu=0,significance=0,level=0;
  unsigned latest=0,latestNode=0;
  void begin(unsigned node,unsigned unit)
  {
    if(unit!=latest || node!=latestNode)
    {
      tu=significance=level=0;
      latest=unit;latestNode=node;
    }
  }
  void commit(unsigned g,unsigned r,unsigned anchor,unsigned y)
  {
    const int x=int(y)*1024-(2*int(anchor)+1);
    per[g].add(x);
    if(g==0||g==1||g==2||g==8||g==9)
      structure.add(g==2 ? -x:x);
    if(g>=8 && g<=13)
    {
      texture.add(x);
      tu+=x;
      if (g==12)significance+=x;
      if (g==13)level+=x;
    }
    residual[(anchor>r)+2*(anchor<r)].add(x);
  }
};
inline unsigned band(int x,int n=256)
{
  return unsigned(1024+std::clamp(x/n,-1023,1023));
}
} // namespace Atg83
