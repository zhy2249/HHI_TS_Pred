// Compare the two production paths, including the exact path's CF10 accesses.
#include "CommonLib/TsR8Prediction.h"
#include <array>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>

using namespace TsFixedPrediction;

namespace
{
struct State
{
  int rice = 0, range = 15;
  int hood[5]{};
  RateTable table;
};

void check(bool condition, const char *reason)
{
  if (!condition) { throw std::runtime_error(reason); }
}

auto bins(RateTable &table)
{
  return std::array<BinFracBits *, 6>{&table.gt1, &table.parity, &table.gt[0],
                                     &table.gt[1], &table.gt[2], &table.gt[3]};
}

struct Counts
{
  int64_t sparse = 0, units = 0, binary = 0, fallback = 0, ties = 0, vetoes = 0;
};

void test(State &s, Counts &counts, bool output, int parent, int reported, int code, int level)
{
  const int limit = 1 << s.range;
  const auto cost = [&](int a) { return s.table.cost(a, s.rice, s.range); };
  int result[2]{};
  R8Decision reference;
  for (int i = 0; i < 2; ++i)
  {
    const int method = i ? 17 : 11;
    const R8Decision d = r8Decision(method, s.hood, limit, cost, cost);
    int calls = 0;
    const auto counted = [&](int a) {
      check(a > 0 && a <= limit, "illegal CF10 query");
      ++calls;
      return cost(a);
    };
    const int special = r8PairPredictor(method, s.hood, limit, counted);
    check((special == -1) == (d.count > 2), "fallback classifier differs from the original P0");
    const int expectedCalls = d.count == 2 ? (d.candidates[1] == 2 ? 2 : 3) : 0;
    check(calls == expectedCalls, "unexpected CF10 access in the exact classifier");
    result[i] = special < 0 ? d.predictor : special;
    check(result[i] == d.predictor, "exact evaluator differs from the detailed predictor");
    if (parent == method)
    {
      check(reported == result[i], "native recorded predictor differs");
      check(remap(level, reported) == code && inverseRemap(code, {reported,0}) == level, "native rank mismatch");
    }
    if (d.count == 2 && method == 11 && d.rawWinner != 0 && d.predictor == 0) { ++counts.vetoes; }
    if (method == 17) { reference = d; }
  }
  const int n = reference.count;
  if (n == 0) { ++counts.sparse; }
  else if (n == 1) { ++counts.units; }
  else if (n == 2) {
    ++counts.binary;
    if (reference.regrets[0] == reference.regrets[1]) { ++counts.ties; }
  }
  else { ++counts.fallback; }
  if (output)
  {
    std::cout << s.rice << ' ' << s.range;
    for (int a : s.hood) { std::cout << ' ' << a; }
    for (const auto pair : bins(s.table)) { std::cout << ' ' << pair->intBits[0] << ' ' << pair->intBits[1]; }
    std::cout << ' ' << result[0] << ' ' << result[1] << ' ' << n << ' ' << reference.rawWinner;
    if (n == 2) { std::cout << ' ' << reference.regrets[0] << ' ' << reference.regrets[1]; }
    std::cout << '\n';
  }
}

void report(const char *name, const Counts &c)
{
  std::cerr << name << " sparse=" << c.sparse << " units=" << c.units << " pair=" << c.binary
            << " fallback=" << c.fallback << " tied_risks=" << c.ties << " vetoes=" << c.vetoes << '\n';
}
}

int main()
{
  try
  {
    std::string line;
    Counts observed;
    while (std::getline(std::cin, line))
    {
      State s{};
      int parent, predict, code, level;
      std::istringstream in(line);
      in >> parent >> predict >> code >> level >> s.rice >> s.range;
      for (int &a : s.hood) { in >> a; }
      for (auto pair : bins(s.table)) { in >> pair->intBits[0] >> pair->intBits[1]; }
      check(bool(in) && (parent == 11 || parent == 17), "invalid recorded input");
      test(s, observed, true, parent, predict, code, level);
    }
    report("recorded", observed);
    Counts synthetic;
    // All 4^5 five-position layouts, including repeated and distinct levels, legal
    // signed-magnitude extremes and equal/one-sided/two-sided fractional prices.
    for (int v : {2, 6, 10, 32767, 32768})
      for (int k = 0; k <= 8; ++k)
        for (unsigned pattern = 0; pattern < 5; ++pattern)
          for (int layout = 0; layout < 1024; ++layout)
          {
            State s{};
            s.rice = k;
            const std::array<int,4> levels{0,1,v,v == 2 ? 3 : 2};
            int pos = layout;
            for (int &a : s.hood) { a = levels[pos % 4]; pos /= 4; }
            unsigned index = 0;
            for (auto pair : bins(s.table))
            {
              for (unsigned bin = 0; bin < 2; ++bin,++index)
              {
                const std::array<uint32_t,5> prices{0, 0xffffffffu, bin ? 0xffffffffu : 0u,
                    bin ? 0u : 0xffffffffu, (index*7919u + 1361u)*(index+1)};
                pair->intBits[bin] = prices[pattern];
              }
            }
            // Include sparse/direct, all-unit, binary with/without 1, and mixed
            // dense shapes in the independent Lean sample at Rice 0, 4 and 8.
            constexpr std::array<int,14> replay{0,1,5,21,42,85,170,341,342,426,682,684,757,1023};
            const bool exportCase = k % 4 == 0 && std::binary_search(replay.begin(), replay.end(), layout);
            test(s, synthetic, exportCase, 0,0,0,0);
          }
    report("synthetic", synthetic);
    State outside{};
    const auto price = [](int) { return int64_t(0); };
    int rejections = 0;
    for (auto [parent,value] : std::array<std::pair<int,int>,3>{{{11,-1},{17,32769},{12,0}}})
    {
      outside.hood[4] = value;
      try { (void)r8PairPredictor(parent, outside.hood, 32768, price); }
      catch (const std::exception &) { ++rejections; }
    }
    check(rejections == 3, "invalid native mode or magnitude accepted");
    return 0;
  }
  catch (const std::exception &error) { std::cerr << error.what() << '\n'; return 1; }
}
