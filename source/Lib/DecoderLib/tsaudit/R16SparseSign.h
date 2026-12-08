// Fixed-q sign-conditioned rank experiment on the unmodified R8-17 stream.
#pragma once
#include "CommonLib/ContextModelling.h"
#include <iostream>

namespace TsAudit
{
inline bool sparseSignAudit()
{
  static const bool enabled = TsFixedPrediction::r8PublicMode(TsFixedPrediction::mode()) == 17 &&
                              std::getenv("TS_R16_SPARSE_SIGN") &&
                              std::string(std::getenv("TS_R16_SPARSE_SIGN")) == "1";
  return enabled;
}

inline int sparseSignNeighbor(const CoeffCodingContext &cctx, int scan, const TCoeff *coeff)
{
  int h[5];
  cctx.r13SupportTS(scan, coeff, h);
  if (h[2] || h[3] || h[4]) { return -1; }
  const int pos = cctx.blockPos(scan);
  if (h[0] > 1 && !h[1]) { return pos - 1; }
  if (h[1] > 1 && !h[0]) { return pos - int(cctx.width()); }
  return -1;
}

// Called immediately after inverse mapping, before the group writes back its signs.
inline void observeSparseSignEarly(const CoeffCodingContext &cctx, int scan, const TCoeff *coeff,
                                   const TsFixedPrediction::R4SignView &signs, int predictor, int coded)
{
  const int neighbor = sparseSignNeighbor(cctx, scan, coeff);
  if (neighbor < 0) { return; }
  const int level = signs.at(cctx.blockPos(scan));
  CHECK(predictor != 0 || std::abs(level) != coded, "Unexpected solitary R8-17 rank");
  std::cout << "@R16SIGNEARLY " << scan << ' ' << level << ' ' << signs.at(neighbor) << '\n';
}

// The finalized signed buffer independently validates the early view for each
// position. Both hypothetical costs come from this CG's actual frozen table.
inline void observeSparseSignFinal(const CoeffCodingContext &cctx, const TCoeff *coeff, int last1, int last2, int rice)
{
  if (cctx.bdpcm() != BdpcmMode::NONE) { return; }
  for (int scan = cctx.minSubPos(); scan <= last1; ++scan)
  {
    const int pos = cctx.blockPos(scan);
    const int level = int(coeff[pos]);
    if (!level) { continue; }
    const int neighbor = sparseSignNeighbor(cctx, scan, coeff);
    if (neighbor < 0) { continue; }
    const int other = int(coeff[neighbor]);
    const int identity = std::abs(level);
    const int promoted = TsFixedPrediction::remap(identity, std::abs(other));
    const int cutoff = scan <= last2 ? 10 : 2;
    const auto &t = cctx.tsRateTable(1);
    const int range = cctx.maxLog2TrDRange();
    std::cout << "@R16SIGNFINAL " << scan << ' ' << level << ' ' << other << ' ' << int(cctx.compID())
              << ' ' << int(neighbor == pos - 1) << ' ' << cutoff << ' ' << rice << ' ' << range;
    for (const auto *pair : {&t.gt1, &t.parity, &t.gt[0], &t.gt[1], &t.gt[2], &t.gt[3]})
      { std::cout << ' ' << pair->intBits[0] << ' ' << pair->intBits[1]; }
    std::cout << ' ' << identity << ' ' << promoted << ' ' << t.cost(identity, rice, range, cutoff)
              << ' ' << t.cost(promoted, rice, range, cutoff) << '\n';
  }
}
}
