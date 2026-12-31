#pragma once
#include "Format.h"
#include <array>
#include <string>
#include <vector>

namespace cabacmodel {
using Scores = std::vector<int16_t>;

struct Model
{
  std::array<Scores,3> group;
  Model();
  const Scores &weights(unsigned g) const { return group.at(g - 1); }
  Scores &weights(unsigned g) { return group.at(g - 1); }
  uint64_t fingerprint(unsigned g) const;
  std::string serialize() const;
  static Model read(const fs::path &path);
  void save(const fs::path &path) const;
};

std::string hexId(uint64_t id);
void describe(const Model &model);
} // namespace cabacmodel
