// Run without video or external probability tables. The receiver has the
// same causal law and externally knows the number of source decisions.
#include "geometry.hpp"
#include <iostream>
using namespace tape;

Prob law(U zeros, U ones) { return { 1 + ones, 2 + zeros + ones }; }

int main()
{
  constexpr size_t  count = 4096;
  Policy            rule { 20, 10, 128, 10, true, true, true };
  Bytes             source;
  std::vector<Prob> q;
  U                 zeros = 0, ones = 0;
  for (size_t i = 0; i < count; i++)
  {
    U x = (i % 13 == 2 || i % 5 == 0);
    q.push_back(law(zeros, ones));
    source.push_back(uint8_t(x));
    ones += x;
    zeros += 1 - x;
  }
  auto out = encode(rule, q, source);
  q.clear();

  zeros = 0;
  ones  = 0;
  Decoder decoder;
  decoder.init(rule, out.bytes);
  Bytes recovered;
  for (size_t i = 0; i < count; i++)
  {
    U x = decoder.read(law(zeros, ones));
    recovered.push_back(uint8_t(x));
    zeros += 1 - x;
    ones += x;
  }
  decoder.finish();
  require(recovered == source, "not reversible");
  std::cout << "restored " << count << " decisions from " << out.bytes.size() << " bytes, " << out.stats.fragments
            << " fragments\n";
}
