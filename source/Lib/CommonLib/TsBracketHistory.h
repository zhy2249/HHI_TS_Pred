#pragma once

#include "CommonDef.h"
#include <array>
#include <cstdint>

namespace TsBracketHistory
{
// Prior odds 32:1 favour R109. Scores are Q15 cost differences.
constexpr int64_t initial = 5 * 32768;
using Scores = std::array<int64_t, 2>;

struct Bank
{
  Scores regular{initial, initial};
  Scores rasl{initial, initial};
};

// Owned by the codec instance. A higher temporal layer cannot modify
// scores needed by a lower one. Skipped RASL pictures never teach the
// regular branch when playback starts at a CRA.
class History
{
  std::array<std::array<Bank, MAX_TLAYER>, MAX_NUM_LAYER_IDS> m_scores{};

public:
  Scores *begin(unsigned layer, unsigned tid, bool rasl, bool enabled,
                bool randomAccess, bool stsa, bool firstCtu)
  {
    CHECK(layer >= MAX_NUM_LAYER_IDS || tid >= MAX_TLAYER, "Invalid TS bracket history index");
    auto &bank = m_scores[layer];
    if (firstCtu && (!enabled || !tid || randomAccess || stsa))
      for (unsigned t = tid; t < bank.size(); ++t) bank[t] = Bank{};
    if (!enabled) return nullptr;
    return rasl ? &bank[tid].rasl : &bank[tid].regular;
  }
};
}
