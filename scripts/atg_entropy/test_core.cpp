#include "geometry.hpp"
#include <iostream>
#include <random>
using namespace tape;
static W    count = 0;
static void check(Policy p, const std::vector<Prob> &q, const Bytes &bits)
{
  Encoded a;
  try
  {
    a = encode(p, q, bits);
  }
  catch (...)
  {
    std::cerr << "bad " << count << " b=" << p.b << " k=" << p.k << " n=" << p.batch << " w=" << p.pass
              << " len=" << bits.size() << std::endl;
    throw;
  }
  auto &s = a.stats;
  require(std::abs(double(s.frontier) - s.allocated - std::log2(s.finalD) - s.lost) < 1e-5, "identity");
  require(s.extra <= s.maxPatch, "boundary");
  Decoder dec;
  dec.init(p, a.bytes);
  for (size_t i = 0; i < bits.size(); i++)
  {
    require(dec.read(q[i]) == bits[i], "roundtrip");
  }
  dec.finish();
  count++;
}
int main()
{
  for (U b = 2; b <= 6; b++)
  {
    for (U k = 0; k <= b; k++)
    {
      for (U n: { 1u, 2u, 4u, 11u })
      {
        for (U pattern = 1; pattern < 1024; pattern++)
        {
          std::vector<Prob> q;
          Bytes             bits;
          for (U i = pattern; i > 1; i /= 2)
          {
            q.push_back({ (i * 3 % 15) + 1, 16 });
            bits.push_back(i & 1);
          }
          for (U v = 0; v < 3; v++)
          {
            check({ b, k, n, b - k, true, v > 0, v > 1 }, q, bits);
          }
        }
      }
    }
  }
  std::cout << "exhaustive " << count << std::endl;
  std::mt19937 rng(931);
  for (U i = 0; i < 800; i++)
  {
    U                 b = 2 + rng() % 27, k = rng() % (b + 1), n = 1 + rng() % 500;
    std::vector<Prob> q;
    Bytes             bits;
    for (U j = 0; j < 1100; j++)
    {
      U f = 1 + rng() % 65535;
      if (i % 5 == 0)
      {
        f = 1;
      }
      q.push_back({ f, 65536 });
      bits.push_back(i % 5 == 0 ? 0 : (rng() & 1));
    }
    check({ b, k, n, U(rng() % (b - k + 1)), bool(i & 1), bool(i & 2) && b + k <= 30, bool(i & 4) }, q, bits);
  }
  std::cout << "stress + exhaustive " << count << std::endl;
}
