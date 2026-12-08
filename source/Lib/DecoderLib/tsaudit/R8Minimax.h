// Observe the existing R8-17 decision on regular nonzero decoded TS positions.
#pragma once
#include "CommonLib/ContextModelling.h"
#include <iostream>

namespace TsAudit
{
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
  if (!enabled && !sparseCosts) { return; }
  int h[5];
  cctx.r13SupportTS(scan, coeff, h);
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
  if (!enabled) { return; }
  const auto decision = cctx.r8PredictionTS(17, scan, coeff, hybrid);
  CHECK(decision.predictor != prediction, "Observed minimax decision differs from decoder");
  const bool differsFromMax = hybrid && h[0] && h[1] && h[0] != h[1] && !h[2] && !h[3] && !h[4];
  const int group = differsFromMax ? 4 : decision.n < 3 ? 0 : decision.count == 1 ? 1 : decision.predictor == decision.rawWinner ? 2 : 3;
  static thread_local unsigned emitted[5]{};
  if (emitted[group] >= 128) { return; }
  ++emitted[group];
  const auto &table = cctx.tsRateTable(int(h[0] > 0) + int(h[1] > 0));
  std::cout << "@R8MIN " << rice << ' ' << cctx.maxLog2TrDRange();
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
