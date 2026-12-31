#pragma once
// Encoder-only DQ8. No syntax, reconstruction or decoder state changes.
#include "CommonLib/DepQuant.h"
#include "CommonLib/UnitTools.h"
#include <algorithm>
#include <cstdio>
#include <cstring>

#if JVET_BJUT_DQ8
namespace Dq8
{
constexpr int maxArea = 32 * 32;
constexpr int maxExtra = 8;
constexpr int minNonzero = 8;
constexpr int numEnds = 4;
constexpr int capacity = numEnds + maxExtra;

struct Word
{
  TCoeff q[maxArea];
  TCoeff sum;
  int    last;
  int    end;
  int    edit;

  void install(TransformUnit& tu, TCoeff& absSum) const
  {
    auto dst = tu.getCoeffs(COMP_Y);
    std::memcpy(dst.buf, q, dst.area() * sizeof(TCoeff));
    tu.lastPos[COMP_Y] = last;
    absSum = sum;
    TU::setCbfAtDepth(tu, COMP_Y, tu.depth, true);
  }
};

struct Paths
{
  Word words[capacity];
  int  count = 0;
  int  baselineK = 0;
};

// Counters describe encoder search calls, including non-winning modes.
struct Stats
{
  unsigned long long blocks = 0, dense = 0, ends = 0, edits = 0, endWins = 0, editWins = 0;
  ~Stats()
  {
    if (blocks)
      std::fprintf(stderr, "DQ8_SEARCH blocks=%llu dense=%llu ends=%llu edits=%llu end_wins=%llu edit_wins=%llu\n",
                   blocks, dense, ends, edits, endWins, editWins);
  }
};

template<class Evaluate>
inline void rerank(const Paths& pool, double baseCost, const Evaluate& evaluate)
{
  static thread_local Stats stats;
  ++stats.blocks;
  stats.dense += pool.baselineK >= minNonzero;
  int winner = 0;
  double best = baseCost;
  for (int i = 1; i < pool.count; ++i)
  {
    const Word& word = pool.words[i];
    if (word.edit < 0) ++stats.ends;
    else ++stats.edits;
    const double cost = evaluate(word);
    if (cost < best)
    {
      winner = i;
      best = cost;
    }
  }
  // Repeat the winning trial only when its reconstruction, signs or entropy
  // state have already been superseded. The original path wins every tie.
  if (winner != pool.count - 1)
  {
    const double committed = evaluate(pool.words[winner]);
    CHECK(committed != best, "DQ8: non-deterministic commit");
  }
  if (winner > 0)
  {
    if (pool.words[winner].edit < 0) ++stats.endWins;
    else ++stats.editWins;
  }
}
} // namespace Dq8
#endif
