// Experimental R20 magnitude syntax. Both neighbours are already reconstructed.
#pragma once

#include <algorithm>
#include <cstdlib>
#include <cstring>

namespace TsIntervalRank
{
constexpr int limit = 32767;

// The remaining signed endpoint is a fixed point. Every intermediate fits int32:
// in particular the largest right-arm energy is at most 3*(limit-1).
inline int encode(int left, int above, int a)
{
  const int low = std::min(left, above);
  if (low <= 1 || a == 0 || a > limit) { return a; }
  const int m = std::min(limit, low);
  const int span = std::min(limit, std::max(left, above)) - m;
  if (a <= m)
  {
    if (a == m) { return 1; }
    const int distance = m - a;
    const int budget = distance - 1;
    const int cheaperRight = std::min(span, budget) + std::max(0, budget - span) / 3;
    return 1 + distance + std::min(limit - m, cheaperRight);
  }
  const int t = a - m;
  const int energy = t + 2 * std::max(0, t - span);
  return 1 + t + std::min(m - 1, energy);
}

inline int decode(int left, int above, int rank)
{
  const int low = std::min(left, above);
  if (low <= 1 || rank == 0 || rank > limit) { return rank; }
  const int m = std::min(limit, low);
  if (rank == 1) { return m; }
  const int span = std::min(limit, std::max(left, above)) - m;
  const auto rights = [&](int k)
  {
    const int free = k <= 2 * span ? k / 2 : span + (k - 2 * span) / 4;
    return std::max(k - (m - 1), std::min(limit - m, free));
  };
  const int k = rank - 1;
  const int nr = rights(k);
  return rights(k - 1) < nr ? m + nr : m - (k - nr);
}
} // namespace TsIntervalRank
