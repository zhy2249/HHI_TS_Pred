// Observe the existing R8-17 decision on regular nonzero decoded TS positions.
#pragma once
#include "CommonLib/ContextModelling.h"
#include <iostream>

namespace TsAudit
{
// Optional chronological CG census for the fixed-q parent replay, including
// empty groups that produce no regular nonzero observations.
inline bool r8ParentGroups()
{
  static const bool enabled = TsFixedPrediction::r8PublicMode(TsFixedPrediction::mode()) == 17 &&
                              std::getenv("TS_R16_PARENT_GROUPS") &&
                              std::string(std::getenv("TS_R16_PARENT_GROUPS")) == "1";
  return enabled;
}
inline void observeR8ParentGroup(const CoeffCodingContext &cctx)
{
  if (r8ParentGroups())
  {
    std::cout << "@R16CGPARENT " << cctx.subSetId() << ' '
              << (((cctx.maxNumCoeff() - 1) >> cctx.log2CGSize()) + 1) << ' ' << int(cctx.compID()) << '\n';
  }
}

inline bool ppsR8Audit()
{
  static const bool on = TsFixedPrediction::mode() == TsFixedPrediction::r16PpsMinimaxReject &&
                         std::getenv("TS_R16_PPS_R8_DUMP") && std::string(std::getenv("TS_R16_PPS_R8_DUMP"))=="1";
  return on;
}

inline int &observedR8PpsDelta()
{
  static thread_local int delta = 0;
  return delta;
}

inline void observeR8PpsTu(int delta)
{
  if (!ppsR8Audit()) { return; }
  observedR8PpsDelta() = delta;
  std::cout << "@R16PPSTU " << delta << '\n';
}

inline void observeR8Minimax(const CoeffCodingContext &cctx, int scan, const TCoeff *coeff,
                             int rice, int cutoff, int code, int decoded, int prediction)
{
  static const bool sparseCosts = std::getenv("TS_R8_SPARSE_COSTS") &&
                                  std::string(std::getenv("TS_R8_SPARSE_COSTS")) == "1" &&
                                  TsFixedPrediction::r8PublicMode(TsFixedPrediction::mode()) == 17;
  static const bool hybrid = TsFixedPrediction::mode() == TsFixedPrediction::r16MinimaxSparseMin;
  static const bool enabled = std::getenv("TS_R8_MINIMAX_DUMP") &&
                              std::string(std::getenv("TS_R8_MINIMAX_DUMP")) == "1" &&
                              (hybrid || TsFixedPrediction::r8PublicMode(TsFixedPrediction::mode()) == 17);
  static const bool compareParents = TsFixedPrediction::r8PublicMode(TsFixedPrediction::mode()) == 17 &&
                                     std::getenv("TS_R16_PARENT_COSTS") &&
                                     std::string(std::getenv("TS_R16_PARENT_COSTS")) == "1";
  const bool pps = ppsR8Audit();
  if (!enabled && !sparseCosts && !pps && !compareParents) { return; }
  int h[5];
  cctx.r13SupportTS(scan, coeff, h);
  if (compareParents)
  {
    const auto minimax = cctx.r8PredictionTS(17, scan, coeff);
    const auto reject = cctx.r8PredictionTS(11, scan, coeff);
    const int alternative = TsFixedPrediction::remap(decoded, reject.predictor);
    CHECK(prediction != minimax.predictor || TsFixedPrediction::remap(decoded, prediction) != code ||
          (minimax.n < 3 && prediction != reject.predictor) || minimax.rawWinner != reject.rawWinner ||
          minimax.margin != reject.margin, "Counterfactual R8 parent provenance");
    const auto &t = cctx.tsRateTable(int(h[0] > 0) + int(h[1] > 0));
    const int range = cctx.maxLog2TrDRange();
    if (r8ParentGroups() && code != alternative)
    {
      std::cout << "@R16CGSTATE " << cutoff << ' ' << rice << ' ' << range;
      for (int a : h) { std::cout << ' ' << a; }
      for (const auto *pair : {&t.gt1,&t.parity,&t.gt[0],&t.gt[1],&t.gt[2],&t.gt[3]})
        { std::cout << ' ' << pair->intBits[0] << ' ' << pair->intBits[1]; }
      std::cout << ' ' << decoded << ' ' << prediction << ' ' << reject.predictor << ' '
                << code << ' ' << alternative << ' ' << t.cost(code,rice,range,cutoff)
                << ' ' << t.cost(alternative,rice,range,cutoff) << '\n';
    }
    std::cout << "@R8PARENT " << int(cctx.compID()) << ' ' << cutoff << ' ' << minimax.n << ' '
              << minimax.current << ' ' << minimax.rawWinner << ' ' << minimax.margin << ' '
              << prediction << ' ' << reject.predictor << ' ' << decoded << ' ' << code << ' ' << alternative
              << ' ' << t.cost(code, rice, range, cutoff) << ' ' << t.cost(alternative, rice, range, cutoff) << '\n';
  }
  if (sparseCosts && h[0] && h[1] && h[0] != h[1] && !h[2] && !h[3] && !h[4])
  {
    const int high = std::max(h[0], h[1]), low = std::min(h[0], h[1]);
    const int alt = TsFixedPrediction::remap(decoded, low);
    CHECK(prediction != high || code != TsFixedPrediction::remap(decoded, high), "Sparse incumbent mismatch");
    const auto &t = cctx.tsRateTable(2);
    const int range = cctx.maxLog2TrDRange();
    std::cout << "@R8SPARSE " << high << ' ' << low << ' ' << decoded << ' ' << cutoff << ' '
              << code << ' ' << alt << ' ' << t.cost(code, rice, range, cutoff) << ' '
              << t.cost(alt, rice, range, cutoff) << '\n';
  }
  if (!enabled && !pps) { return; }
  const int parent = pps && observedR8PpsDelta() >= 6 ? 11 : 17;
  const auto decision = cctx.r8PredictionTS(parent, scan, coeff, hybrid);
  CHECK(decision.predictor != prediction, "Observed minimax decision differs from decoder");
  const bool differsFromMax = hybrid && h[0] && h[1] && h[0] != h[1] && !h[2] && !h[3] && !h[4];
  const int group = differsFromMax ? 4 : decision.n < 3 ? 0 : decision.count == 1 ? 1 : decision.predictor == decision.rawWinner ? 2 : 3;
  static thread_local unsigned emitted[5]{};
  if (emitted[group] >= 128) { return; }
  ++emitted[group];
  const auto &table = cctx.tsRateTable(int(h[0] > 0) + int(h[1] > 0));
  if (pps)
    std::cout << "@R16PPSCASE " << observedR8PpsDelta() << ' ' << parent << ' ' << decision.rawWinner << ' '
              << decision.gain << ' ' << decision.margin << ' ';
  else
    std::cout << "@R8MIN ";
  std::cout << rice << ' ' << cctx.maxLog2TrDRange();
  for (int v : h) { std::cout << ' ' << v; }
  for (const auto *pair : { &table.gt1, &table.parity, &table.gt[0], &table.gt[1], &table.gt[2], &table.gt[3] })
  {
    std::cout << ' ' << pair->intBits[0] << ' ' << pair->intBits[1];
  }
  std::cout << ' ' << code << ' ' << decoded << ' ' << prediction << ' ' << decision.count;
  for (int k = 0; k < decision.count; ++k)
  {
    std::cout << ' ' << decision.candidates[k] << ' ' << decision.scores[k] << ' ' << decision.regrets[k];
  }
  std::cout << '\n';
}
}
