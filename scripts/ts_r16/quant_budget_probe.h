// Included only in the private copy of QuantRDOQ.cpp created by quant_budget.py.
#pragma once
#include <array>
#include <cstdio>

struct R16QuantBudgetProbe
{
  struct Counts
  {
    uint64_t groups = 0, commonEntry = 0, numericDifference = 0, liveDifference = 0;
    uint64_t newLive = 0, followingTrials = 0, differentLevels = 0;
    std::array<unsigned, 5> examples{};
    unsigned trialExamples = 0;
  };
  std::array<Counts, 3> component{};

  void group(CoeffCodingContext &context, const TCoeff *coeff, int estIn, int nativeIn, int nativeOut)
  {
    if (context.isLastSubSet()) { return; }
    const int comp = int(context.compID());
    Counts &c = component[comp];
    const int estOut = context.remRegBins;
    const bool live = estOut != nativeOut && std::max(estOut, nativeOut) >= 4;
    const bool trigger = estIn == nativeIn && live;
    ++c.groups;
    c.commonEntry += estIn == nativeIn;
    c.numericDifference += estOut != nativeOut;
    c.liveDifference += live;
    c.newLive += trigger;
    const unsigned kind = trigger ? 4 : live ? 3 : estOut != nativeOut ? 2 : context.isSigGroup() ? 1 : 0;
    const bool sample = c.examples[kind] < 48;
    if (!sample && !trigger) { return; }

    const int first = context.minSubPos();
    const int last = context.maxSubPos();
    unsigned nonzero = 0, lastRank = 0;
    if (sample)
    {
      ++c.examples[kind];
      std::printf("@R16QBG %d %d %d %d %d %d ", comp, estIn, nativeIn, estOut, nativeOut, last-first+1);
    }
    for (int s = first; s <= last; ++s)
    {
      const int level = std::abs(int(coeff[context.blockPos(s)]));
      const unsigned rank = level ? TsFixedPrediction::remap(level, TsFixedPrediction::rateAction(context,s,coeff)) : 0;
      nonzero += rank != 0;
      lastRank = rank;
      if (sample) { std::printf("%u ",rank); }
    }
    if (sample) { std::printf("\n"); }
    CHECK(trigger && (nonzero != 1 || lastRank < 2 || estIn != last-first+7 || estOut != 4 || nativeOut >= 4),
          "Unexplained live TS-RDOQ budget difference");
  }

  void trial(int comp, int estimated, int actual, unsigned oldLevel, unsigned alternative, int predictor)
  {
    auto &c = component[comp];
    ++c.followingTrials;
    c.differentLevels += oldLevel != alternative;
    if (c.trialExamples < 48)
    {
      ++c.trialExamples;
      std::printf("@R16QBT %d %d %d %u %u %d\n",comp,estimated,actual,oldLevel,alternative,predictor);
    }
  }

  ~R16QuantBudgetProbe()
  {
    for (int comp = 0; comp < 3; ++comp)
    {
      const auto &c = component[comp];
      std::printf("@R16QBEND %d %llu %llu %llu %llu %llu %llu %llu\n",comp,
                  (unsigned long long)c.groups,(unsigned long long)c.commonEntry,
                  (unsigned long long)c.numericDifference,(unsigned long long)c.liveDifference,
                  (unsigned long long)c.newLive,(unsigned long long)c.followingTrials,
                  (unsigned long long)c.differentLevels);
    }
  }
};

inline R16QuantBudgetProbe &r16BudgetProbe()
{
  static thread_local R16QuantBudgetProbe probe;
  return probe;
}
