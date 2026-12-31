#pragma once
#include "Training.h"

namespace cabacmodel {
// Logical zeros: signed table entries are zero, packed tables cancel the
// fixed intercept on every short, long and full-only arithmetic path.
Scores neutralWeights(unsigned group);
void balance(std::vector<Sample> &samples, unsigned group);
void fitZero(const std::vector<Sample> &samples, Model &model, const Settings &config);
} // namespace cabacmodel
