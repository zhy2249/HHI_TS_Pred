#pragma once
#include <algorithm>
#include <cstdint>

// One score per TS coefficient group. The stopping time is the first
// explicit nonzero, including its regular significance bin.
namespace TsPrefixScore
{
inline int observe(int score, unsigned row, unsigned value)
{
  return score + int(value) * 1024 - int(2 * row + 1);
}

inline unsigned project(unsigned row, int score, bool midpoint)
{
  // Signed Q32 slope certified on the frozen R85 development windows.
  // At most 15 preceding explicit flags, |score| <= 15 * 1023.
  constexpr int64_t slope = -1350;
  const unsigned p = 2 * row + 1;
  const int64_t z = (slope * score) * (p * (1024 - p));
  const int d = int(((z < 0 ? -z : z) + INT64_C(4294967296)) >> 33);
  const unsigned full = unsigned(std::clamp(int(row) + (z < 0 ? -d : d), 0, 511));
  return midpoint ? (row + full + 1) / 2 : full;
}
}
