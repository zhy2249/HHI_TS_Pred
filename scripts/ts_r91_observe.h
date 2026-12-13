// Input is the current *partial* history before the coded-block flag.
#pragma once
#include "ts_r87_observe.h"
namespace TsR91
{
inline unsigned evidence(const CompArea &area,unsigned family)
{
  const auto &s=TsTemporal::active;
  CHECK(!s.current,"CBF observation outside final CTU");
  const auto r=s.sites(area);
  if(!r.size() || (!r.x && !r.y))return 0;
  const unsigned mask=family==0?63:family==1?3:60;
  const auto &g=*s.current;
  auto vote=[&](unsigned x,unsigned y) { return g.level.at(y*g.stride+x)&mask ? 1 : -1; };
  int index=3;
  if(r.x)index-=vote(r.x-1,r.y);
  if(r.y)index-=vote(r.x,r.y-1);
  return unsigned(index);
}
}
