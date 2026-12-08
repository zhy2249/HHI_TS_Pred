// Reprice the same *selected* TS block under four modes from its actual decoder entry
// contexts. This decoder-only diagnostic never supplies state to the real decoding path.
#pragma once
#include "Replay.h"
#include <iostream>
#include <map>
#include <memory>

namespace R16FixedQ
{
using Action = TsFixedPrediction::MagnitudeAction;
constexpr std::array<const char *, 9> sources = {
  "current", "r16_median", "r16_axial", "r16_rank2", "r16_median_inter", "r16_median_intra",
  "r16_median_ibc", "r16_median_nonibc", "r16_median_pps32"
};

inline bool enabled()
{
  static const bool on = [] {
    const char *flag = std::getenv("TS_R16_FIXEDQ");
    CHECK(flag && std::string(flag) != "1", "TS_R16_FIXEDQ must be 1 or absent");
    return flag != nullptr;
  }();
  return on;
}

struct Totals
{
  uint64_t blocks = 0, positions = 0, nonzero = 0;
  std::array<uint64_t, 4> fractionalBits{};
  uint64_t medianLower = 0, medianHigher = 0, gain = 0, loss = 0;
};

class Collector
{
  std::unique_ptr<TsAudit::Snapshot> m_block;
  std::array<std::array<Totals, NUMBER_OF_PREDICTION_MODES>, 3> m_totals{};
  std::map<int, uint64_t> m_ppsInitialQps;
  uint64_t m_visited = 0, m_bdpcm = 0, m_checked = 0;
  size_t m_native = 0;

public:
  Collector()
  {
    CHECK(std::getenv("TS_CORPUS") || std::getenv("TS_SCORE_AUDIT") || std::getenv("TS_R15_AUDIT"),
          "Select a single decoder observer");
    const auto it = std::find(sources.begin(), sources.end(), std::string(TsFixedPrediction::name()));
    CHECK(it == sources.end(), "Unsupported native R16 source for fixed-q replay");
    m_native = std::distance(sources.begin(), it);
  }

  TsAudit::Native *begin(const TransformUnit &tu, CompID comp, const Ctx &contexts)
  {
    CHECK(m_block, "Overlapping R16 fixed-q blocks");
    ++m_visited;
    if (tu.cu->getBdpcmMode(comp) != BdpcmMode::NONE) { ++m_bdpcm; return nullptr; }
    m_block = std::make_unique<TsAudit::Snapshot>();
    TsAudit::captureIdentity(*m_block, tu, comp);
    const auto &slice = *tu.cu->slice;
    m_block->rice = 1 + (slice.m_sps->m_spsRangeExtension.m_tsrcRicePresentFlag ? slice.m_tsrcIndex : 0);
    m_block->budget = (tu.blocks[comp].area() * 7) >> 2;
    m_block->entry = TsAudit::saveContext(contexts);
    return &m_block->native;
  }

  void end(const TransformUnit &tu, CompID comp, const Ctx &contexts)
  {
    if (!m_block) { return; }
    auto &s = *m_block;
    TsAudit::captureGeometry(s, tu, comp);
    s.exit = TsAudit::saveContext(contexts);
    std::array<std::vector<Action>, 4> actions;
    CoeffCodingContext geometry(tu, comp, false, BdpcmMode::NONE);
    for (int scan = 0; scan < int(s.q.size()); ++scan)
    {
      int h[5];
      geometry.r13SupportTS(scan, s.q.data(), h);
      const int upper = std::max(h[0], h[1]);
      const int median = std::clamp(h[2], std::min(h[0], h[1]), upper);
      const int axial = std::max({median, std::min(h[0], h[3]), std::min(h[1], h[4])});
      actions[0].push_back({upper, 0});
      actions[1].push_back({median, 0});
      actions[2].push_back({axial, 0});
      actions[3].push_back(median <= 1 && upper > 2 ? Action{upper, 1} : Action{median, 0});
    }
    const int kind = int(tu.cu->predMode);
    CHECK(kind < 0 || kind >= NUMBER_OF_PREDICTION_MODES, "Unknown CU prediction mode");
    size_t nativeAction = m_native;
    if (m_native == 4) { nativeAction = kind == MODE_INTER ? 1 : 0; }
    if (m_native == 5) { nativeAction = kind == MODE_INTRA ? 1 : 0; }
    if (m_native == 6) { nativeAction = kind == MODE_IBC ? 1 : 0; }
    if (m_native == 7) { nativeAction = kind != MODE_IBC ? 1 : 0; }
    if (m_native == 8)
    {
      const int initialQp = 26 + tu.cu->slice->m_pps->m_picInitQPMinus26;
      ++m_ppsInitialQps[initialQp];
      nativeAction = initialQp >= 32 ? 1 : 0;
    }
    auto &total = m_totals[comp][kind];
    std::array<uint64_t, 4> rates{};
    for (size_t i = 0; i < actions.size(); ++i)
    {
      auto result = TsAudit::replay(s, actions[i]);
      if (i == nativeAction) { TsAudit::validateNative(s, result); }
      rates[i] = result.bins.bits;
      total.fractionalBits[i] += rates[i];
    }
    ++m_checked;
    ++total.blocks;
    total.positions += s.q.size();
    total.nonzero += std::count_if(s.q.begin(), s.q.end(), [](TCoeff v){ return v != 0; });
    if (rates[1] < rates[0]) { ++total.medianLower; total.gain += rates[0] - rates[1]; }
    if (rates[1] > rates[0]) { ++total.medianHigher; total.loss += rates[1] - rates[0]; }
    m_block.reset();
  }

  void finish(bool success) const
  {
    if (!success) { return; }
    CHECK(m_block || m_visited != m_checked + m_bdpcm, "Incomplete R16 fixed-q replay");
    for (size_t comp = 0; comp < m_totals.size(); ++comp)
      for (int kind = 0; kind < NUMBER_OF_PREDICTION_MODES; ++kind)
      {
        const auto &t = m_totals[comp][kind];
        std::cout << "@R16FIXEDQ " << comp << ' ' << kind << ' ' << t.blocks << ' ' << t.positions << ' ' << t.nonzero;
        for (auto rate : t.fractionalBits) { std::cout << ' ' << rate; }
        std::cout << ' ' << t.medianLower << ' ' << t.medianHigher << ' ' << t.gain << ' ' << t.loss << '\n';
      }
    for (const auto &[qp, count] : m_ppsInitialQps) { std::cout << "@R16PPS " << qp << ' ' << count << '\n'; }
    std::cout << "@R16FIXEDQ_END " << sources[m_native] << ' ' << m_visited << ' ' << m_bdpcm << ' ' << m_checked << '\n';
  }
};

inline Collector &collector() { static Collector c; return c; }
}
