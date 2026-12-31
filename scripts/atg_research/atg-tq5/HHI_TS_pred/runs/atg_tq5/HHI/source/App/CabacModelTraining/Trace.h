#pragma once
#include "Format.h"
#include <array>
#include <vector>

namespace cabacmodel {
struct Sample
{
  std::string split, label;
  double weight;
  fs::path path;
  uint64_t input, seed;
};

struct Bin
{
  unsigned raw, truth, predicted, size;
  int bias, slot;
  std::array<Hit, maxHits> hits;
};
struct Visitor
{
  virtual ~Visitor() = default;
  virtual void start() = 0;
  virtual void regular(const Bin &bin) = 0;
  virtual void align() = 0;
  virtual void nonterminal() = 0;
  virtual void finish(uint64_t bypass, unsigned bytes) = 0;
};
std::vector<Sample> manifest(const fs::path &path, unsigned group);
void visit(const Sample &s, unsigned group, Visitor &visitor);
} // namespace cabacmodel
