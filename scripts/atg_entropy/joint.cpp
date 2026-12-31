// Experimental adapter for one jointly distributed 16-outcome source.
// Integer weights represent the joint law exactly. The two coordinate
// systems use the very same measure, not independently fitted probabilities.
#include "geometry.hpp"
#include "reference.hpp"
#include <numeric>
using namespace tape;
namespace
{
using Wide = __uint128_t;
struct Model
{
  const W *masses;
  U        size;
  U        cutAt(U v, U j, W cumulative, W total) const
  {
    require(total > 0 && total <= (W(1) << 54) && v >= size, "joint size");
    return j + U((Wide(v - size) * cumulative + total / 2) / total);
  }
  Cell operator()(size_t i, U v, U x) const
  {
    const W *m     = masses + i * size;
    W        total = std::accumulate(m, m + size, W(0)), cur = 0;
    require(x < size, "joint index");
    U      lo  = 0;
    double div = 0;
    Cell   cell {};
    for (U j = 0; j < size; j++)
    {
      U hi = cutAt(v, j + 1, cur += m[j], total);
      require(m[j] && hi > lo, "zero frequency");
      double p = double(m[j]) / total;
      div += p * std::log2(p * v / (hi - lo));
      if (j == x)
      {
        cell = { lo, hi - lo, p, 0 };
      }
      lo = hi;
    }
    cell.divergence = div;
    return cell;
  }
  U read(Decoder &reader) const
  {
    return reader.readCell(
      [&](U v, U pos, U &off, U &width)
      {
        W total = std::accumulate(masses, masses + size, W(0)), cur = 0;
        for (U j = 0; j < size; j++)
        {
          U hi = cutAt(v, j + 1, cur += masses[j], total);
          if (pos < hi)
          {
            width = hi - off;
            return j;
          }
          off = hi;
        }
        throw std::logic_error("out of support");
      });
  }
};
Policy policy(U size) { return { 20, 10, size == 16 ? 32u : 128u, 10, true, false }; }
}   // namespace
extern "C" int joint_encode(const W *m, U size, const uint8_t *x, U n, uint8_t *out, U cap, double *stats)
try
{
  auto a = assemble(policy(size), Model { m, size }, Bytes(x, x + n));
  require(a.bytes.size() <= cap, "output size");
  std::copy(a.bytes.begin(), a.bytes.end(), out);
  stats[0] = a.stats.ideal;
  stats[1] = a.stats.allocated;
  stats[2] = a.stats.lost;
  stats[3] = double(a.stats.fragments);
  stats[4] = double(a.stats.frontier);
  stats[5] = double(a.stats.written);
  stats[6] = a.stats.divergence;
  return int(a.bytes.size());
}
catch (...)
{
  return -1;
}
extern "C" Decoder *joint_start(const uint8_t *payload, U bytes, U size)
try
{
  Decoder d;
  d.init(policy(size), Bytes(payload, payload + bytes));
  return new Decoder(std::move(d));
}
catch (...)
{
  return nullptr;
}
extern "C" int joint_read(Decoder *d, const W *m, U size)
try
{
  return int(Model { m, size }.read(*d));
}
catch (...)
{
  return -1;
}
extern "C" int joint_end(Decoder *d)
{
  int code = 0;
  try
  {
    d->finish();
  }
  catch (...)
  {
    code = 1;
  }
  delete d;
  return code;
}
