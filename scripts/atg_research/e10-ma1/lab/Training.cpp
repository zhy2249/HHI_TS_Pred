#include "Training.h"
#include "E10Probability.h"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <iomanip>
#include <map>
#include <numeric>

namespace cabacmodel {
namespace {
// j counts renormalizations, including the up-to-six shift of rare bins.
// EP values change the low register but neither the interval width nor the
// number of renormalizations. Their total length suffices for byte accounting.
struct Range
{
  unsigned width = 510;
  uint64_t j = 0;

  unsigned interval(unsigned row, unsigned y) const
  {
    const unsigned rare = 1 + ((width * std::min(row, 511u - row)) >> 9);
    return y == (row >> 8) ? width - rare : rare;
  }
  void step(unsigned row, unsigned y)
  {
    width = interval(row, y);
    const int bound = y == (row >> 8) ? 1 : 6;
    for (int n = 0; n < bound && width < 256; ++n)
    {
      width <<= 1;
      ++j;
    }
  }
  void nonterminal()
  {
    width -= 2;
    if (width < 256) { width <<= 1; ++j; }
  }
  uint64_t bytes(uint64_t ep) const
  {
    // Terminal LPS takes seven shifts. Finish and align as in BinEncoder.
    return (j + ep + 7 + 9) / 8;
  }
};

// Individual moves use the exact quantized row at the current entry state.
// A joint update is accepted only after a new replay from every reset.
constexpr int deltas[] = {-1, 1, -2, 2, -4, 4};
struct Votes
{
  uint64_t seen = 0;
  double gain[6]{};
};
struct Change
{
  unsigned index;
  int delta;
  double gain;
};

struct Replay final : Visitor
{
  const Scores &weights;
  const unsigned group;
  const bool checkRows;
  const double sampleWeight;
  std::vector<Votes> *votes;
  Metrics stats;
  Range ref, trial;
  std::array<e10::Moment, 6> feedback{};
  Replay(const Scores &w, unsigned g, bool check, double scale, std::vector<Votes> *v)
    : weights(w), group(g), checkRows(check), sampleWeight(scale), votes(v)
  {}
  void start() override
  {
    ref = trial = Range{};
    feedback = {};
    ++stats.streams;
    stats.rowsHash = e10weights::appendByte(stats.rowsHash, 0xff);
  }
  void align() override { ref.width = trial.width = 256; }
  void nonterminal() override { ref.nonterminal(); trial.nonterminal(); }
  unsigned project(const Bin &b, int d) const
  {
    if (!b.size) return b.raw;
    if (group == 1) return e10::oddsRow(b.raw, std::clamp(48 + d, 0, 96));
    if (group == 3) return e10::oddsRow(b.raw, std::clamp(d + 194, 0, 384) >> 2);
    const int adjusted = b.slot < 0 ? d : feedback[b.slot].restore(d);
    const unsigned row = unsigned(e10::parallel(int(b.raw), adjusted));
    if (row > 511) throw std::runtime_error("W1 projection overflow");
    return row;
  }
  void propose(const Bin &b, int sum, unsigned row)
  {
    const unsigned oldWidth = trial.interval(row, b.truth);
    // The same bin often uses many tables with the same scale. Cache all
    // counterfactuals that produce the same displacement in score units.
    double cache[10]{};
    unsigned ready = 0;
    for (unsigned i = 0; i < b.size; ++i)
    {
      const Hit &h = b.hits[i];
      auto &v = (*votes)[h.index];
      ++v.seen;
      const unsigned power = h.scale == 1 ? 0 : h.scale == 2 ? 1 : h.scale == 4 ? 2 : 3;
      const unsigned count = group == 3 && h.scale == 1 ? 6 : 4;
      for (unsigned k = 0; k < count; ++k)
      {
        const unsigned key = 2 * power + k;
        if (!(ready & (1u << key)))
        {
          const auto q = project(b, sum + deltas[k] * int(h.scale));
          const unsigned after = trial.interval(q, b.truth);
          cache[key] = sampleWeight * std::log2(double(after) / oldWidth);
          ready |= 1u << key;
        }
        v.gain[k] += cache[key];
      }
    }
  }
  void regular(const Bin &b) override
  {
    int d = b.bias;
    for (unsigned i = 0; i < b.size; ++i)
    {
      const auto &h = b.hits[i];
      d += int(weights[h.index]) * int(h.scale);
    }
    unsigned row = project(b, d);
    if (checkRows && row != b.predicted)
      throw std::runtime_error("seed row mismatch at bin " + std::to_string(stats.bins));
    if (votes && b.size) propose(b, d, row);
    ref.step(b.raw, b.truth);
    trial.step(row, b.truth);
    if (b.slot >= 0)
    {
      // W1 consumes the *new* requested row, never the row of the input
      // stream or the row captured with another version of the weights.
      feedback[b.slot].observe(std::clamp(d, -24, 24), int(row), int(b.truth));
      ++stats.feedback;
    }
    stats.rowsHash = e10weights::appendByte(stats.rowsHash, uint8_t(row));
    stats.rowsHash = e10weights::appendByte(stats.rowsHash, uint8_t(row >> 8));
    ++stats.bins;
    stats.scored += b.size != 0;
  }
  void finish(uint64_t ep, unsigned bytes) override
  {
    require(ref.bytes(ep) == bytes, "Current substream length mismatch");
    stats.bytes += trial.bytes(ep);
    stats.currentBytes += bytes;
    stats.bits += double(trial.j + ep + 7);
  }
};

struct Cost
{
  double bits = 0, bytes = 0, current = 0;
  void add(const Metrics &m, double wt)
  {
    bits += wt * m.bits;
    bytes += wt * m.bytes;
    current += wt * m.currentBytes;
  }
};

Cost trainingCost(const std::vector<Sample> &samples, const Scores &w, unsigned g, std::vector<Votes> *votes)
{
  Cost result;
  for (const auto &s : samples)
  {
    if (s.split != "train") continue;
    Replay v(w, g, false, s.weight, votes);
    visit(s, g, v);
    result.add(v.stats, s.weight);
  }
  return result;
}

std::vector<Change> choose(const Settings &cfg, const std::vector<Votes> &votes,
                           const Scores &w, const Scores &initial)
{
  std::vector<Change> changes;
  for (unsigned i = 0; i < votes.size(); ++i)
  {
    const auto &v = votes[i];
    if (v.seen < cfg.minCount) continue;
    const bool nibble = packed(cfg.group, i / 64);
    const int prior = w[i] - initial[i];
    Change best{i, 0, 0};
    for (unsigned k = 0; k < 6; ++k)
    {
      const int step = deltas[k], next = w[i] + step;
      if (next < (nibble ? 0 : -128) || next > (nibble ? 15 : 127)) continue;
      const double penalty = cfg.ridge * (step * step + 2 * prior * step);
      const double gain = v.gain[k] - penalty;
      if (gain > best.gain && v.gain[k] > 0) best = {i, step, gain};
    }
    if (best.delta) changes.push_back(best);
  }
  std::stable_sort(changes.begin(), changes.end(),
                   [](const Change &a, const Change &b) { return a.gain > b.gain; });
  return changes;
}
} // namespace

double evaluate(const std::vector<Sample> &samples, const Model &model, unsigned group, bool includeTest,
                const Model *initial, bool ignoreSeed)
{
  const Model compiled;
  const auto tag = model.fingerprint(group);
  const auto built = compiled.fingerprint(group);
  std::map<std::string, Cost> totals;
  for (const auto &s : samples)
  {
    if (!includeTest && s.split == "test") continue;
    const Model &source = s.seed == built || !initial ? compiled : *initial;
    require(ignoreSeed || s.seed == tag || s.seed == source.fingerprint(group), "trace seed differs from both compiled and selected model");
    if (!ignoreSeed && s.seed != tag)
    {
      Replay seed(source.weights(group), group, true, 1, nullptr);
      visit(s, group, seed);
    }
    Replay v(model.weights(group), group, !ignoreSeed && s.seed == tag, 1, nullptr);
    visit(s, group, v);
    const Metrics &m = v.stats;
    totals[s.split].add(m, s.weight);
    std::cout << "sample=" << s.label << " split=" << s.split << " streams=" << m.streams
              << " bins=" << m.bins << " scored=" << m.scored << " feedback=" << m.feedback
              << " current_bytes=" << m.currentBytes << " model_bytes=" << m.bytes
              << " rows=" << hexId(m.rowsHash) << (ignoreSeed ? " seed_rows=ignored-zero\n" : " seed_rows=verified\n");
  }
  for (const auto &kv : totals)
  {
    const auto &c = kv.second;
    std::cout << "split=" << kv.first << " weighted_current_bytes=" << c.current
              << " weighted_model_bytes=" << c.bytes << " weighted_shifts=" << c.bits
              << " payload_pct=" << 100.0 * (c.bytes / c.current - 1) << '\n';
  }
  const auto valid = totals.find("valid");
  return valid == totals.end() ? -1.0 : valid->second.bytes;
}

void keepIfBetter(const std::vector<Sample> &samples, unsigned group, Scores &current,
                  const Scores &attempt, const char *stage)
{
  const auto before = trainingCost(samples, current, group, nullptr);
  const auto after = trainingCost(samples, attempt, group, nullptr);
  const bool keep = after.bits < before.bits && after.bytes <= before.bytes;
  if (keep) current = attempt;
  std::cout << "stage=" << stage << " accepted=" << keep << " shifts=" << before.bits << " -> "
            << after.bits << " bytes=" << before.bytes << " -> " << after.bytes << '\n';
}

void fit(const std::vector<Sample> &samples, Model &model, const Settings &settings)
{
  require(std::any_of(samples.begin(), samples.end(), [](const Sample &s) { return s.split == "train"; }),
          "missing train samples");
  const unsigned g = settings.group;
  Scores &w = model.weights(g);
  const Scores initial = w;
  for (unsigned pass = 0; pass < settings.passes; ++pass)
  {
    std::vector<Votes> votes(w.size());
    Cost before = trainingCost(samples, w, g, &votes);
    auto changes = choose(settings, votes, w, initial);
    if (settings.maxUpdates && changes.size() > settings.maxUpdates)
      changes.resize(settings.maxUpdates);
    bool accept = false;
    for (size_t n = changes.size(); n; n /= 2)
    {
      Scores attempt = w;
      for (size_t i = 0; i < n; ++i)
        attempt[changes[i].index] += int16_t(changes[i].delta);
      auto candidate = trainingCost(samples, attempt, g, nullptr);
      if (candidate.bits < before.bits && candidate.bytes <= before.bytes)
      {
        std::cout << "pass=" << pass+1 << " proposed=" << changes.size() << " accepted=" << n
                  << " train_shifts=" << before.bits << " -> " << candidate.bits
                  << " train_bytes=" << before.bytes << " -> " << candidate.bytes << '\n';
        w.swap(attempt);
        accept = true;
        break;
      }
    }
    if (!accept)
    {
      std::cout << "pass=" << pass+1 << " proposed=" << changes.size() << " accepted=0\n";
      break;
    }
  }
  unsigned changed = 0;
  for (size_t i = 0; i < w.size(); ++i) changed += w[i] != initial[i];
  std::cout << "changed_cells=" << changed << '\n';
}
} // namespace cabacmodel
