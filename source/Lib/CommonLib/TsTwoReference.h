#pragma once
#include "TsSupportWords.h"
#include "TsTemporalHistory.h"
#include <algorithm>
#include <array>

namespace TsTwoReference
{
// The two frozen leaves use the midpoint of the native CABAC probability
// row. The trained table is shared by both sides of the bitstream.
constexpr unsigned oddsRow(unsigned row, int shift)
{
  const unsigned yes=unsigned(64+std::max(shift,0))*(2*row+1);
  const unsigned no=unsigned(64+std::max(-shift,0))*(1023-2*row);
  return std::min(511u,512*yes/(yes+no));
}

constexpr auto corrections(int shift)
{
  std::array<uint16_t,512> values{};
  for(unsigned i=0;i<values.size();++i)values[i]=uint16_t(oddsRow(i,shift));
  return values;
}
inline constexpr auto fewerRecent=corrections(-30);
inline constexpr auto moreRecent=corrections(7);

inline unsigned select(unsigned row,unsigned recent,unsigned older)
{
  if(recent==older)return row;
  return recent<older?fewerRecent[row]:moreRecent[row];
}

inline void pack(TsTemporal::History &h)
{
  h.wordStride=(h.stride+63)/64;
  const unsigned height=(h.height+3)/4;
  h.occupied.assign(h.wordStride*height,0);
  for(unsigned y=0;y<height;++y)
  {
    const auto *level=h.level.data()+y*h.stride;
    auto *word=h.occupied.data()+y*h.wordStride;
    for(unsigned x=0;x<h.stride;++x)
      word[x/64]|=uint64_t(level[x]!=0)<<(x%64);
  }
}

// References from a different SPS can have a complete byte grid without an
// occupancy bitmap. Both paths count the identical physical support.
template<class Rect>
inline unsigned area(const TsTemporal::History &h,const Rect &r)
{
  if(h.wordStride)return TsSupportWords::count(h.occupied,h.wordStride,r.x,r.y,r.X,r.Y);
  unsigned n=0;
  for(unsigned y=r.y;y<r.Y;++y)
    for(unsigned x=r.x;x<r.X;++x)n+=h.level[y*h.stride+x]!=0;
  return n;
}
}
