#pragma once
#include "TsR19Trial.h"
#if JVET_BJUT_TS_R19_MASK
#include "ContextModelling.h"
#include "TsRateReplay.h"
#include "UnitTools.h"
#include <algorithm>
#include <array>
#include <atomic>
#include <cinttypes>
#include <cmath>
#include <cstring>
#include <mutex>
#include <vector>

namespace TsR19
{
struct CountBins
{
  void encodeBin(unsigned, unsigned) {}
  void encodeBinEP(unsigned) {}
  void encodeRemAbsEP(unsigned, unsigned, unsigned, int) {}
};

inline int alternative(int level, unsigned option)
{
  const int magnitude = std::abs(level);
  if (option == 1 && magnitude > 1) { return level > 0 ? level - 1 : level + 1; }
  if (option == 2 && magnitude && magnitude < 32767) { return level > 0 ? level + 1 : level - 1; }
  return level;
}

struct Site
{
  int position;
  uint8_t neighbors;
  std::array<int64_t, 3> distortion;
};

// Optional shadow diagnostics: up to eighteen whole TUs, regardless of video
// length. The original per-site dequantization is retained only until sampling.
struct Samples
{
  std::atomic_bool seen[3][3][2]{};

  bool needed(unsigned mask, int n) const
  {
    const unsigned size = n <= 16 ? 0 : (n <= 64 ? 1 : 2);
    for (unsigned r = 0; r < 3; ++r)
      if ((mask & (1U << r)) && (!seen[r][size][0].load() || !seen[r][size][1].load())) { return true; }
    return false;
  }
};

inline Samples &samples() { static Samples data; return data; }

// Support and signs are fixed. Each mapped price touches only a site, its left
// parent and its upper parent. The three coordinates have distinct colors.
class Grid
{
public:
  Grid(TransformUnit &tu, const Ctx &ctx, const TCoeff *original, unsigned rice)
    : m_width(int(tu.Y().width)), m_height(int(tu.Y().height)), m_rice(rice),
      m_geometry(tu, COMP_Y, false, BdpcmMode::NONE), m_cutoff(m_width * m_height)
  {
    m_geometry.remRegBins = m_width * m_height * 7 / 4;
    m_geometry.initSubblock(0);
    m_geometry.freezeTsRateContext(ctx);
    int budget = m_geometry.remRegBins;
    CountBins count;
    for (int group = 0; group <= m_geometry.lastSubSet(); ++group)
    {
      m_geometry.initSubblock(group);
      const int first = m_geometry.minSubPos(), last = m_geometry.maxSubPos();
      for (int scan = first; scan <= last; ++scan)
      {
        if (original[m_geometry.blockPos(scan)]) { m_geometry.setSigGroup(); break; }
      }
      if (!m_geometry.isSigGroup()) { continue; }
      const auto predict = [&](int scan) {
        const int p = m_geometry.blockPos(scan);
        return std::max(left(original, p), above(original, p));
      };
      const auto ends = TsFixedPrediction::replayRateCG(m_geometry, original, predict, budget, rice, count);
      for (int scan = first; scan <= last; ++scan)
      {
        m_cutoff[m_geometry.blockPos(scan)] = scan <= ends.pass2 ? 10 : (scan <= ends.pass1 ? 2 : 0);
      }
    }
  }

  int left(const TCoeff *q, int p) const  { return p % m_width ? std::abs(q[p - 1]) : 0; }
  int above(const TCoeff *q, int p) const { return p >= m_width ? std::abs(q[p - m_width]) : 0; }
  int color(int p) const { return (p % m_width + 2 * (p / m_width)) % 3; }

  int64_t rate(const Site &site, int magnitude, const TCoeff *q, unsigned role) const
  {
    const int p = site.position;
    const int predictor = role == 1 ? 0 : std::max(left(q, p), above(q, p));
    const auto &table = m_geometry.tsRateTable(site.neighbors);
    return m_cutoff[p]
      ? table.cost(TsFixedPrediction::remap(magnitude, predictor), m_rice, 15, m_cutoff[p])
      : int64_t(TsFixedPrediction::riceLength(magnitude, m_rice, 15)) << SCALE_BITS;
  }

  unsigned select(const Site &site, const TCoeff *q, unsigned role, unsigned *local) const
  {
    const int p = site.position, a = std::abs(q[p]);
    std::array<int64_t, 3> cost = site.distortion;
    for (unsigned i = 0; i < cost.size(); ++i)
    {
      const int magnitude = std::abs(alternative(q[p], i));
      cost[i] += 256 * rate(site, magnitude, q, role);
    }
    if (local) { *local = unsigned(std::min_element(cost.begin(), cost.end()) - cost.begin()); }
    if (role == 3)
    {
      if (a > 1)     { cost[1] -= 256 * children(q, p, a - 1); }
      if (a < 32767) { cost[2] += 256 * children(q, p, a); }
    }
    return unsigned(std::min_element(cost.begin(), cost.end()) - cost.begin());
  }

  void trace(unsigned role, const QpParam &qp, const TCoeff *src, const std::vector<TCoeff> &original,
             const std::array<std::vector<TCoeff>, 3> &inverse, const std::vector<TCoeff> &proposal,
             const std::array<std::vector<Site>, 3> &colors, double scale, int64_t weight,
             unsigned edits, unsigned affected) const
  {
    const int n = m_width * m_height;
    const unsigned size = n <= 16 ? 0 : (n <= 64 ? 1 : 2);
    if (samples().seen[role - 1][size][edits != 0].exchange(true)) { return; }
    int64_t change = 0;
    for (const auto &color : colors)
      for (const auto &site : color)
      {
        const int p = site.position, a = std::abs(original[p]), b = std::abs(proposal[p]);
        const unsigned k = b == a ? 0 : (b < a ? 1 : 2);
        change += site.distortion[k] - site.distortion[0] +
                  256 * (rate(site, b, proposal.data(), role) - rate(site, a, original.data(), role));
      }
    std::lock_guard<std::mutex> lock(traceOutputMutex());
    uint64_t bits;
    std::memcpy(&bits, &scale, sizeof(bits));
    std::printf("@R19T %u %d %d %u %d %d %d %" PRIu64 " %" PRId64 " %u %u %" PRId64,
                role, m_width, m_height, m_rice, 1 << m_geometry.log2CGSize(), qp.per(true), qp.rem(true),
                bits, weight, edits, affected, change);
    const auto pair = [](const BinFracBits &f) { std::printf(" %u %u", f.intBits[0], f.intBits[1]); };
    for (int k = 0; k < 3; ++k) { pair(m_geometry.tsRateTable(k).gt1); }
    const auto &table = m_geometry.tsRateTable(0);
    pair(table.parity);
    for (const auto &gt : table.gt) { pair(gt); }
    for (int p = 0; p < n; ++p)
      std::printf(" %d %d %d %d %d %d %d %d",int(m_geometry.blockPos(p)),int(m_cutoff[p]),int(src[p]),
                  int(original[p]),int(inverse[0][p]),int(inverse[1][p]),int(inverse[2][p]),int(proposal[p]));
    std::printf("\n");
  }

private:
  int m_width, m_height;
  unsigned m_rice;
  CoeffCodingContext m_geometry;
  std::vector<uint8_t> m_cutoff;

  int64_t exchange(const TCoeff *q, int p, int otherParent, int lower) const
  {
    const int b = std::abs(q[p]);
    if (!m_cutoff[p] || otherParent > lower || (b != lower && b != lower + 1)) { return 0; }
    const unsigned neighbors = unsigned(left(q, p) != 0) + unsigned(above(q, p) != 0);
    const auto &table = m_geometry.tsRateTable(neighbors);
    const auto difference = table.cost(lower + 1, m_rice, 15, m_cutoff[p]) -
                            table.cost(1, m_rice, 15, m_cutoff[p]);
    return b == lower ? difference : -difference;
  }

  int64_t children(const TCoeff *q, int p, int lower) const
  {
    int64_t difference = 0;
    if (p % m_width + 1 < m_width) { difference += exchange(q, p + 1, above(q, p + 1), lower); }
    if (p + m_width < m_width * m_height)
    {
      difference += exchange(q, p + m_width, left(q, p + m_width), lower);
    }
    return difference;
  }
};

template<class Inverse>
void finishQuantization(TransformUnit &tu, const Ctx &ctx, const QpParam &qp, const TCoeff *src,
                        TCoeff *q, const Inverse &dequantize)
{
  Trial *trial = activeTrial;
  if (!trial || trial->tu != &tu) { return; }
  const int count = tu.Y().area();
  if (!trial->collect)
  {
    if (trial->inject)
    {
      CHECK(trial->visited || int(trial->inject->levels.size()) != count, "Unexpected R19 replay topology");
      std::copy(trial->inject->levels.begin(), trial->inject->levels.end(), q);
      trial->visited = true;
    }
    return;
  }
  if (trial->visited)
  {
    // This owner required multiple quantizations. Keep its original result.
    trial->candidates.clear();
    trial->representative.fill(0);
    return;
  }
  trial->visited = true;
  const auto &sps = *tu.cs->sps;
  const int rice = 1 + (sps.m_spsRangeExtension.m_tsrcRicePresentFlag ? tu.cu->slice->m_tsrcIndex : 0);
  if (sps.m_bitDepths[ChannelType::LUMA] != 10 || sps.getMaxLog2TrDynamicRange(ChannelType::LUMA) != 15 ||
      !count || count > 1024 || tu.Y().width > 32 || tu.Y().height > 32 || rice < 1 || rice > 8 ||
      qp.per(true) < 0 || qp.per(true) > 12 || qp.rem(true) < 0 || qp.rem(true) > 5 ||
      TU::needsBlockSizeTrafoScale(tu, COMP_Y))
  {
    return;
  }
  std::array<std::vector<Site>, 3> colors;
  if (std::none_of(q, q + count, [](TCoeff level) { return level != 0; })) { return; }
  Grid grid(tu, ctx, q, unsigned(rice));
  for (int p = 0; p < count; ++p)
  {
    if (!q[p]) { continue; }
    if (q[p] < -32767 || q[p] > 32767 || src[p] < -32768 || src[p] > 32767 || (q[p] < 0) != (src[p] < 0)) { return; }
    uint8_t neighbors = uint8_t((grid.left(q, p) != 0) + (grid.above(q, p) != 0));
    colors[grid.color(p)].push_back({p, neighbors, {}});
  }

  const int64_t weight = int64_t(256 * trial->distortionScale + 0.5);
  const std::vector<TCoeff> original(q, q + count);
  std::vector<TCoeff> inverse(count);
  const bool trace = options().trace && samples().needed(trial->mask, count);
  std::array<std::vector<TCoeff>, 3> tracePlanes;
  CoeffBuf plane(inverse.data(), tu.Y());
  for (unsigned k = 0; k < 3; ++k)
  {
    for (const auto &color : colors)
      for (const auto &site : color) { q[site.position] = alternative(original[site.position], k); }
    dequantize(plane);
    if (trace) { tracePlanes[k] = inverse; }
    for (auto &color : colors)
      for (auto &site : color)
      {
        const auto delta = int64_t(src[site.position]) - inverse[site.position];
        site.distortion[k] = weight * delta * delta;
      }
  }
  std::copy(original.begin(), original.end(), q);

  for (unsigned role = 1; role <= 3; ++role)
  {
    if (!(trial->mask & (1U << (role - 1)))) { continue; }
    std::vector<TCoeff> proposal = original;
    unsigned edits = 0, affected = 0;
    for (const auto &color : colors)
      for (const auto &site : color)
      {
        unsigned local = 0;
        const unsigned k = grid.select(site, proposal.data(), role, trace ? &local : nullptr);
        if (trace) { edits += k != 0; affected += k != local; }
        proposal[site.position] = alternative(original[site.position], k);
      }
    if (trace) { grid.trace(role, qp, src, original, tracePlanes, proposal, colors,
                            trial->distortionScale, weight, edits, affected); }
    if (proposal == original) { continue; }
    const auto same = [&](const Candidate &previous) { return previous.levels == proposal; };
    const auto previous = std::find_if(trial->candidates.begin(), trial->candidates.end(), same);
    if (previous == trial->candidates.end())
    {
      trial->representative[role - 1] = role;
      trial->candidates.push_back({role, std::move(proposal)});
    }
    else { trial->representative[role - 1] = previous->role; }
  }
}
}
#endif
