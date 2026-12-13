// Differential check for the x86 luma ALF coefficient and clip layout.
// A fresh block reuses the same backing arrays with different parameter sets.
#include "CommonLib/x86/AdaptiveLoopFilterEcmX86.h"
#include <array>
#include <cstdio>
#include <cstring>
#include <random>

namespace
{
constexpr int numClasses = AlfParameters::MAX_NUM_ALF_CLASSES;
constexpr int numValues  = numClasses * MAX_NUM_ALF_LUMA_COEFF;

// Each original shuffle selector operates on two vectors of eight shorts.
// Recover the scalar source index by following the operations in reverse.
int sourceIndex(int transpose, int index)
{
  for (int i = shuffleTime13FixedBasedLongLength[transpose] - 1; i >= 0; --i)
  {
    const auto &pair = shuffleOp13FixedBasedLongLength[transpose][i];
    if (index / 8 != pair[0] && index / 8 != pair[1])
    {
      continue;
    }
    const int out = index / 8 == pair[0] ? 0 : 1;
    const int selector = shuffleTab13FixedBasedLongLength[transpose][i][out][index % 8];
    const int lane = (selector & 0x0f) / 2;
    index = 8 * pair[(selector >> 7) & 1] + lane;
  }
  return index;
}

template<int pairs>
bool verify(std::mt19937 &random)
{
  int8_t scales[numClasses];
  short coefficients[numValues];
  Pel clips[numValues];
  for (int block = 0; block < 16; ++block)
  {
    for (auto &scale : scales)
    {
      scale = int8_t(random() % 16);
    }
    for (int i = 0; i < numValues; ++i)
    {
      coefficients[i] = short(int(random() % 65536) - 32768);
      clips[i] = Pel(random() % 32768);
    }
    LumaFilterCache cache;
    for (int call = 0; call < 512; ++call)
    {
      AdaptiveLoopFilterEcm::AlfClassifier keys[8];
      for (int x = 0; x < 8; ++x)
      {
        // First visit every key in each lane, then repeat and mix them.
        keys[x] = call < 100 ? call : (random() % (4 * numClasses));
      }
      __m128i params[2][2][pairs];
      int32_t actualScale[8];
      cache.prepare(keys, scales, coefficients, clips, params, actualScale);
      for (int x = 0; x < 8; ++x)
      {
        const int cls = keys[x] >> 2;
        if (actualScale[x] != AdaptiveLoopFilterEcm::ALF_SCALE_FACTOR[scales[cls]])
        {
          return false;
        }
        for (int p = 0; p < pairs; ++p)
        {
          for (int kind = 0; kind < 2; ++kind)
          {
            int16_t lanes[8];
            std::memcpy(lanes, &params[x / 4][kind][p], sizeof(lanes));
            for (int half = 0; half < 2; ++half)
            {
              const int i = cls * MAX_NUM_ALF_LUMA_COEFF + sourceIndex(keys[x] & 3, 2 * p + half);
              const int expected = kind == 0 ? coefficients[i] : clips[i];
              if (lanes[2 * (x % 4) + half] != expected)
              {
                return false;
              }
            }
          }
        }
      }
    }
  }
  return true;
}
}   // namespace

int main()
{
  std::mt19937 random(82);
  if (!verify<18>(random) || !verify<20>(random))
  {
    return 1;
  }
  std::puts("two layouts, 100 classifier keys, 32 blocks, 131072 pixel lanes verified");
  return 0;
}
