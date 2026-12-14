// Compare the compact decoder headers to the original complete table.
// Exercise both presence masks for every combination of history bytes.
#include "TsStrongNeighbour.h"
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>

struct Rect
{
  unsigned x, y, n;
  unsigned size() const { return n; }
};
struct History
{
  unsigned stride = 2;
  std::array<uint8_t,4> level{};
};

int main(int argc, char **argv)
{
  if (argc != 2) return 1;
  std::ifstream in(argv[1]);
  int expected;
  for (unsigned g = 0; g < 14; ++g)
  {
    bool active = false;
    for (unsigned s = 0; s < 6; ++s)
    {
      if (TsStrongDelta::route[g][s] >= std::size(TsStrongDelta::offset)) return 2;
      for (unsigned j = 0; j < 512; ++j)
      {
        if (!(in >> expected) || expected < 0 || expected > 511) return 3;
        if (TsStrongNeighbour::select(g, s, j) != unsigned(expected)) return 4;
        if (s == 0 && unsigned(expected) != j) return 5;
        active |= unsigned(expected) != j;
      }
    }
    if (active != TsStrongDelta::enabled[g]) return 6;
  }
  std::string extra;
  if (in >> extra) return 7;
  History state;
  for (unsigned c = 0; c < 3; ++c)
  {
    const auto peak = [c](unsigned byte) {
      return c == 0 ? byte % 4 : std::max((byte / 4) % 4, (byte / 16) % 4);
    };
    for (unsigned l = 0; l < 256; ++l)
      for (unsigned t = 0; t < 256; ++t)
      {
        const auto a = peak(l), b = peak(t);
        const unsigned k = (a>0) + (b>0);
        const unsigned h = (a>1) + (b>1);
        const unsigned s = k==0 ? 0 : k==1 ? 1+h : 3+h;
        if (TsStrongNeighbour::slot(c,l,t) != s) return 8;
        state.level[2] = uint8_t(l);
        state.level[1] = uint8_t(t);
        const unsigned g = (l+t)%14, j = l+t;
        if (TsStrongNeighbour::adjust(state,Rect{1,1,1},c,g,j)!=TsStrongNeighbour::select(g,s,j))
          return 9;
        for (Rect r : {Rect{0,1,1},Rect{1,0,1},Rect{1,1,0}})
          if (TsStrongNeighbour::adjust(state,r,c,g,j)!=j) return 10;
      }
  }
  std::cout << "rows=43008 neighbourhoods=196608 excluded=589824\n";
}
