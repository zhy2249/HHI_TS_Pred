#include "EncoderLib/BinEncoder.h"
#include <iostream>

namespace
{
unsigned exchangeQuotient(unsigned value, int previous, unsigned rice, unsigned cutoff, unsigned limit)
{
  const unsigned base = cutoff == 0 ? 1 : 0;
  if (previous <= static_cast<int>(base)) { return value; }
  const unsigned residue = value % (1u << rice);
  const unsigned low = (base << rice) + residue;
  const unsigned high = (static_cast<unsigned>(previous) << rice) + residue;
  if (high > limit) { return value; }
  if (value == low) { return high; }
  return value == high ? low : value;
}

unsigned codeLength(BitEstimator_Std &model, unsigned value, unsigned rice, unsigned range)
{
  model.resetBits();
  model.encodeRemAbsEP(value, rice, COEF_REMAIN_BIN_REDUCTION, range);
  return static_cast<unsigned>(model.getEstFracBits() >> SCALE_BITS);
}
}

int main()
{
  BitEstimator_Std model;
  int last = -1, older = -1, lastCut = -1;
  unsigned rice = 0, range = 0;
  char record;
  while (std::cin >> record)
  {
    if (record == 'g')
    {
      if (!(std::cin >> rice >> range) || range < 1 || range > 15 || rice > range) { return 1; }
      last = older = lastCut = -1;
      std::cout << "g " << rice << ' ' << range << '\n';
      continue;
    }
    unsigned cutoff, prefix, value, length;
    if (record != 'r' || !(std::cin >> cutoff >> prefix >> value >> length)) { return 2; }
    if ((cutoff != 0 && cutoff != 2 && cutoff != 10) ||
        (cutoff == 0 ? prefix != 0 : prefix < cutoff || prefix > cutoff + 1) ||
        prefix >= (1u << range) || value > (1u << range)) { return 3; }
    if (lastCut != static_cast<int>(cutoff)) { last = older = -1; }
    const unsigned maxMagnitude = (1u << range) - 1;
    const unsigned limit = cutoff == 0 ? maxMagnitude : (maxMagnitude - prefix) / 2;
    const unsigned one = exchangeQuotient(value, last, rice, cutoff, limit);
    const int repeated = last == older ? last : -1;
    const unsigned two = exchangeQuotient(value, repeated, rice, cutoff, limit);
    if (codeLength(model, value, rice, range) != length ||
        exchangeQuotient(one, last, rice, cutoff, limit) != value ||
        exchangeQuotient(two, repeated, rice, cutoff, limit) != value) { return 4; }
    std::cout << "r " << cutoff << ' ' << prefix << ' ' << value << ' ' << length << ' '
              << one << ' ' << codeLength(model, one, rice, range) << ' '
              << two << ' ' << codeLength(model, two, rice, range) << '\n';
    older = last;
    last = static_cast<int>(value >> rice);
    lastCut = static_cast<int>(cutoff);
  }
  return std::cin.eof() ? 0 : 5;
}
