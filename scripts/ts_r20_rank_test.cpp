// Compile with -Isource/Lib/CommonLib. Output is a bounded Lean replay corpus.
#include "TsIntervalRank.h"
#include <array>
#include <iostream>
#include <numeric>
#include <vector>

int main()
{
  constexpr int M = TsIntervalRank::limit;
  std::vector<int> order(M);
  const std::array<int, 10> ends{0, 1, 2, 3, 9, 17, M/2, M-1, M, M+1};
  for (const int l : ends)
  {
    for (const int u : ends)
    {
      const auto energy = [&](int a) { return a + std::abs(a-l) + std::abs(a-u); };
      std::iota(order.begin(), order.end(), 1);
      std::sort(order.begin(), order.end(), [&](int a, int b)
      { return std::make_pair(energy(a), a) < std::make_pair(energy(b), b); });
      for (int rank = 0; rank <= M+1; ++rank)
      {
        const int a = rank == 0 || rank > M ? rank : order[rank-1];
        const int got = TsIntervalRank::encode(l,u,a);
        const int restored = TsIntervalRank::decode(l,u,rank);
        if (got != rank || restored != a) { return 1; }
        if (rank < 20 || rank % 509 == 0 || rank >= M-2)
        { std::cout << l << ' ' << u << ' ' << a << ' ' << got << ' ' << restored << '\n'; }
      }
    }
  }
}
