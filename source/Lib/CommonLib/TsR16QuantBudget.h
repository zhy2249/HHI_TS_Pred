#pragma once
#include <algorithm>

#ifndef JVET_BJUT_TS_R16_RDOQ_CF2
#define JVET_BJUT_TS_R16_RDOQ_CF2 0
#endif
#ifndef JVET_BJUT_TS_R16_RDOQ_SUFFIX_CF2
#define JVET_BJUT_TS_R16_RDOQ_SUFFIX_CF2 0
#endif
#if JVET_BJUT_TS_R16_RDOQ_CF2 != 0 && JVET_BJUT_TS_R16_RDOQ_CF2 != 1
#error JVET_BJUT_TS_R16_RDOQ_CF2 must be 0 or 1
#endif
#if JVET_BJUT_TS_R16_RDOQ_SUFFIX_CF2 != 0 && JVET_BJUT_TS_R16_RDOQ_SUFFIX_CF2 != 1
#error JVET_BJUT_TS_R16_RDOQ_SUFFIX_CF2 must be 0 or 1
#endif
#if (JVET_BJUT_TS_R16_RDOQ_CF2 || JVET_BJUT_TS_R16_RDOQ_SUFFIX_CF2) && !JVET_BJUT_TS_FIXED_PREDICTOR
#error The R16 RDOQ CF2 experiment requires the TS predictor master
#endif

#if JVET_BJUT_TS_R16_RDOQ_CF2 || JVET_BJUT_TS_R16_RDOQ_SUFFIX_CF2
namespace TsFixedPrediction
{
// The first-pass balance is exact while regular bins are available. Balances
// below four all mean bypass. Discarding a group restores its entry.
class R16QuantBudget
{
public:
  explicit R16QuantBudget(int initial) : m_groupEntry(initial) {}

  void beginGroup()
  {
    m_firstLeft = m_groupEntry;
    m_greaterBins = 0;
  }

  bool firstPassActive() const { return m_firstLeft >= 4; }

  bool correctBypass(int estimated) const
  {
    return estimated < 4 && firstPassActive() && m_firstLeft < m_greaterBins + 4;
  }

  bool correctFull(int estimated, int remainingPositions, bool seenNonzero) const
  {
    // A retained significant group pays at least one first-pass bin per remaining
    // position, and at least one more when the prefix was entirely zero.
    return estimated >= 8 && firstPassActive() &&
           m_firstLeft < m_greaterBins + 4 + remainingPositions + int(!seenNonzero);
  }

  static int fullDebit(int firstPassBins, int mappedMagnitude)
  {
    return firstPassBins + std::min(4, mappedMagnitude / 2);
  }

  void accept(int mappedMagnitude, bool inferredSignificance)
  {
    m_firstLeft -= int(!inferredSignificance);
    if (mappedMagnitude)
    {
      m_firstLeft -= 2 + int(mappedMagnitude > 1);
      m_greaterBins += std::min(4,mappedMagnitude / 2);
    }
  }

  void finishGroup(bool retained)
  {
    if (retained) { m_groupEntry = std::max(0,m_firstLeft - m_greaterBins); }
  }

private:
  int m_groupEntry;
  int m_firstLeft = 0;
  int m_greaterBins = 0;
};
}
#endif
