#pragma once
#include "Model.h"
#include "Trace.h"

namespace cabacmodel {
struct Metrics
{
  uint64_t bins = 0, scored = 0, feedback = 0, streams = 0, bytes = 0, currentBytes = 0;
  uint64_t rowsHash = initialChecksum;
  double bits = 0;
};
struct Settings
{
  unsigned group = 0, passes = 2, minCount = 16;
  double ridge = 0.02;
  unsigned maxUpdates = 0; // per pass, zero means no extra cap
  bool requireValid = false;
  bool cold = false;
  double smooth = 180;
  unsigned integerPasses = 1;
};
double evaluate(const std::vector<Sample> &samples, const Model &model, unsigned group, bool includeTest,
                const Model *initial = nullptr, bool ignoreSeed = false);
void keepIfBetter(const std::vector<Sample> &samples, unsigned group, Scores &current,
                  const Scores &attempt, const char *stage);
void fit(const std::vector<Sample> &samples, Model &model, const Settings &settings);
} // namespace cabacmodel
