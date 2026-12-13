// Cover the endpoints, ties and partial words not guaranteed by a video corpus.
#include "CommonLib/TsTemporalOnline.h"
#include "CommonLib/TsTwoReference.h"
#include "CommonLib/TsSignMargin.h"
#include <array>
#include <cstdio>
#include <limits>
#include <random>

static unsigned originalMass(int64_t best, int64_t value)
{
  constexpr unsigned cutoff = 25 * 32768;
  if (value <= std::numeric_limits<int64_t>::max() - cutoff && best >= value + cutoff)
  {
    return 0;
  }
  const unsigned index = unsigned(best - value + 128) / 256;
  const unsigned octave = (index + 127) / 128;
  const unsigned m = TsTemporalEvidence::mantissa[(128 - index % 128) % 128];
  return octave ? (m + (1u << (octave - 1))) >> octave : m;
}

static bool checkMass()
{
  for (int d = 0; d <= 25 * 32768 + 1; ++d)
  {
    for (int64_t best : { INT64_MIN + d, INT64_C(0), INT64_MAX })
    {
      if (originalMass(best, best - d) != TsTemporalOnline::mass(best, best - d))
      {
        return false;
      }
    }
  }
  return TsTemporalOnline::mass(INT64_MAX, INT64_MIN) == 0;
}

static bool checkGrid(std::mt19937 &random)
{
  TsTemporal::History history;
  history.height = 19;
  for (unsigned width = 1; width <= 513; ++width)
  {
    history.width = 4 * width - 1;
    history.stride = width;
    history.level.resize(width * 5);
    for (int repeat = 0; repeat < 8; ++repeat)
    {
      for (auto &value : history.level)
      {
        value = uint8_t(random());
      }
      if (repeat == 0 || repeat == 1 || repeat == 7)
      {
        std::fill(history.level.begin(), history.level.end(), repeat == 1 ? 255 : 0);
      }
      TsTwoReference::pack(history);
      for (unsigned y = 0; y < 5; ++y)
      {
        for (unsigned i = 0; i < history.wordStride; ++i)
        {
          uint64_t expected = 0;
          for (unsigned b = 0; b < 64 && 64 * i + b < width; ++b)
          {
            expected |= uint64_t(history.level[y * width + 64 * i + b] != 0) << b;
          }
          if (expected != history.occupied[y * history.wordStride + i])
          {
            return false;
          }
        }
      }
    }
  }
  return true;
}

static bool checkSignPairs(std::mt19937 &random)
{
  TsSignMargin::PatternLoss loss;
  std::array<unsigned, 256> costs;
  for (unsigned trial = 0; trial < 5000; ++trial)
  {
    const unsigned length = 1u << (1 + random() % 8);
    const unsigned start = (random() % (256 / length)) * length;
    const unsigned family = random() % 8;
    loss.first = random() % 3;
    loss.last = loss.first + 1 + random() % 60;
    for (unsigned k = start; k < start + length; ++k)
    {
      unsigned sum = 0;
      for (int j = loss.first; j < loss.last; ++j)
      {
        loss.samples[k][j] = trial % 4 ? random() % 512 : 3;
        sum += loss.samples[k][j];
      }
      costs[k] = sum * 256 + k;
    }
    const auto left = costs.begin() + start;
    const auto right = left + length / 2;
    const unsigned a = *std::min_element(left, right);
    const unsigned b = *std::min_element(right, left + length);
    const unsigned best = std::min(a, b) & 255;
    const unsigned low = std::min(a, b) >> 8;
    const unsigned high = std::max(a, b) >> 8;
    const uint64_t gap = high - low;
    uint64_t power = 0;
    for (int j = loss.first; j < loss.last; ++j)
    {
      const int delta = int(loss.samples[a & 255][j]) - loss.samples[b & 255][j];
      power += int64_t(delta) * delta;
    }
    const unsigned expected = TsSignMargin::bucket(2 * (loss.last - loss.first) * gap, low + high + 2) / 4
                            + 4 * (TsSignMargin::bucket(gap * gap, power) / 4);
    const unsigned actual = loss.confidence(costs, start, length, family, false, best);
    if (TsSignMargin::shift(family, length, actual, false) != TsSignMargin::shift(family, length, expected, false))
    {
      return false;
    }
  }
  return true;
}

int main()
{
  std::mt19937 random(26082);
  if (!checkMass() || !checkGrid(random) || !checkSignPairs(random))
  {
    return 1;
  }
  std::puts("2457607 scores, 92520 grid words and 5000 sign pairs verified");
  return 0;
}
