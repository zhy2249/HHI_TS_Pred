// Known support of three states on a binary pair: {00, 01, 10}.
// Each atom is a separate open fragment with a uniform model.
#include "joint.cpp"
#include <iostream>
#include <iomanip>
int main()
{
  constexpr U    n = 12288;
  Bytes          digits(n);
  std::vector<W> weights(n * 3, 1);
  for (U i = 0; i < n; i++)
  {
    digits[i] = i % 3;
  }
  // A fixed balanced order makes the three empirical counts identical.
  for (U k: { 0u, 10u })
  {
    Policy  p { 20, k, 1, 20 - k, true };
    auto    a = assemble(p, Model { weights.data(), 3 }, digits);
    Decoder d;
    d.init(p, a.bytes);
    for (auto x: digits)
    {
      require(Model { weights.data(), 3 }.read(d) == x, "ternary decoding");
    }
    d.finish();
    auto s = a.stats;
    std::cout << std::setprecision(13) << "k=" << k << " ideal=" << s.ideal << " allocated=" << s.allocated
              << " lost=" << s.lost << " frontier=" << s.frontier << " support=" << s.support << " bits=" << s.physical
              << " bits/atom=" << double(s.physical) / n << "\n";
  }
}
