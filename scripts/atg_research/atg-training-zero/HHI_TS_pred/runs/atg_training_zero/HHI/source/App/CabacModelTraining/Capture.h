#pragma once
#include <cstdint>

namespace cabacmodel {
void start(unsigned byteLocation);
void finish(unsigned byteLocation);
void align();
void nonterminal();
void bypass(unsigned count);
void regular(unsigned raw, unsigned predicted, unsigned truth, int slot);
void address(unsigned table, unsigned addr, unsigned scale);
int recordScore(int score);
void openTrace(const char *input, const char *out);
void closeTrace();

// Signed tables use direct subscripting in the model. Only the collector
// replaces these arrays with a proxy. Group 3's signed rows follow joint4.
struct SignedTable
{
  const int8_t (*weights)[64];
  unsigned base;
  struct Row
  {
    const int8_t *weights;
    unsigned table;
    int operator[](unsigned x) const
    {
      address(table, x, 1);
      return weights[x];
    }
  };
  Row operator[](unsigned i) const { return {weights[i], base + i}; }
};
} // namespace cabacmodel
