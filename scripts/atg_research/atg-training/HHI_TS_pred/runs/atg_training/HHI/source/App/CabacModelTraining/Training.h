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
};
double evaluate(const std::vector<Sample> &samples, const Model &model, unsigned group, bool includeTest,
              const Model *initial = nullptr);
void fit(const std::vector<Sample> &samples, Model &model, const Settings &settings);
} // namespace cabacmodel
