// A finite, reversible entropy transducer for causal binary trees.
// The terminal rank of one fragment also carries bits of the next fragment.
// Public planning depends on source paths, never on private entropy registers.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <array>
#include <stdexcept>
#include <vector>

namespace tape
{
using U     = uint32_t;
using W     = uint64_t;
using Bytes = std::vector<uint8_t>;
inline void require(bool ok, const char *what)
{
  if (!ok)
  {
    throw std::runtime_error(what);
  }
}
inline U lg(W x)
{
  require(x != 0, "log(0)");
  return 63 - __builtin_clzll(x);
}
inline W mask(U k) { return (W(1) << k) - 1; }
inline U pow2(U k) { return U(1) << k; }

struct Policy
{
  U    b, k, batch, pass;
  bool folded;
  bool absorb   = false;
  bool shortEnd = false;
  U    guard() const { return batch + b + 2 * k + 8; }
  void check() const
  {
    require(b >= 2 && b <= 28 && k <= b && pass <= b - k && batch > 0 && (!absorb || (b + k <= 30 && batch < 65536)),
            "bad geometry");
  }
};
struct Prob
{ U f, n; }; // P(1)=f/n, positive on both branches
struct Step
{ U volume, offset, shift; };
struct Cut
{
  U before, after, returned, passive;
  W span; // number of chosen representatives in each residue class
};
struct Stats
{
  W      decisions = 0, fragments = 0, physical = 0, support = 0, frontier = 0;
  W      flipped = 0, terminal = 0, restored = 0, raw = 0, back = 0, pass = 0, written = 0, extra = 0, finalD = 0,
         maxPatch = 0;
  double ideal = 0, allocated = 0, lost = 0, divergence = 0;
};

inline U perm(U r, U v, bool folded)
{
  // Invert even ranks and keep odd ranks fixed. The same operation works
  // over Z/(2^b) when x is only a congruence, including unsigned wraparound.
  return folded && !(r & 1) ? ((v - 1) & ~U(1)) - r : r;
}
inline U split(U v, Prob p)
{
  require(p.n > p.f && p.f > 0 && p.n <= pow2(28), "bad frequency");
  return std::max<U>(1, std::min<U>(v - 1, (W(v) * p.f + p.n / 2) / p.n));
}
inline U shifts(U size, U b) { return size >= pow2(b) ? 0 : b - lg(size); }

// Largest uniform recovery at the requested untouched suffix, followed by
// the largest suffix achieving the same transfer. No iterative tuning.
inline Cut cut(U v, U d, Policy p)
{
  const W cap  = W(v >> p.pass) * d;
  const U t    = p.pass + lg(cap) - p.k;
  const U next = U(cap >> (t - p.pass));
  U       w    = std::min(t, p.b);
  while (w > p.pass && W(v >> w) * d < (W(next) << (t - w)))
  {
    --w;
  }
  require(next >= pow2(p.k) && next < pow2(p.k + 1), "spill out of bounds");
  return { d, next, t, w, W(next) << (t - w) };
}

struct Encoded
{
  Bytes bytes;
  Stats stats;
};
struct Fragment
{
  size_t first, last;
  U      end;
  Cut    c;
};
// Invert the suffix permutation without trying any terminal ranks.
// The lifted map is evaluated modulo 2^w, even off the actual branch.
inline U lift(const std::vector<Step> &steps, const Fragment &f, U tail, bool folded)
{
  U      n     = 0;
  size_t start = f.last;
  while (start > f.first && n < f.c.passive)
  {
    n += steps[--start].shift;
  }
  U z = U(W(tail) >> n);
  for (size_t i = start; i < f.last; i++)
  {
    auto st = steps[i];
    n -= st.shift;
    z = ((perm(z, st.volume, folded) - st.offset) << st.shift) | U((W(tail) >> n) & mask(st.shift));
  }
  return z & U(mask(f.c.passive));
}

// An alphabet is specified by allocating disjoint cells in each local
// volume. Real-valued logarithms are used exclusively for evaluation.
struct Cell
{
  U      offset, width;
  double probability, divergence;
};
struct Binary
{
  const std::vector<Prob> &probs;
  Cell                     operator()(size_t i, U volume, U x) const
  {
    require(x <= 1, "nonbinary");
    Prob   q = probs.at(i);
    U      f = split(volume, q);
    double a = double(q.f) / q.n, r = double(f) / volume;
    return { x ? volume - f : 0, x ? f : volume - f, x ? a : 1 - a,
             a * std::log2(a / r) + (1 - a) * std::log2((1 - a) / (1 - r)) };
  }
};
template<class Model> Encoded attempt(Policy p, const Model &alloc, const Bytes &symbols, W target)
{
  p.check();

  Stats                 st;
  std::vector<Step>     steps;
  std::vector<Fragment> packets;
  U                     d    = 1;
  const U               base = pow2(p.b);
  for (size_t i = 0; i < symbols.size();)
  {
    size_t     start = i, stop = std::min(i + p.batch, symbols.size());
    const bool tail      = p.absorb && target <= st.frontier + p.guard();
    const U    bonus     = tail ? lg(d) : 0;
    const U    precision = p.b + bonus;
    U          v         = tail ? d * base : base;
    if (tail)
    {
      stop        = symbols.size();
      st.terminal = stop - i;
      st.restored = bonus;
    }
    W h = p.b;
    for (; i < stop; i++)
    {
      Cell cell  = alloc(i, v, symbols[i]);
      U    width = cell.width;
      require(width > 0 && width <= v && cell.offset <= v - width, "bad cell");
      U shift = shifts(width, precision);
      steps.push_back({ v, cell.offset, shift });
      h += shift;
      st.ideal -= std::log2(cell.probability);
      st.divergence += cell.divergence;
      st.allocated -= std::log2(double(width) / v);
      v = width << shift;
      if (p.absorb && !tail && h >= p.b + p.batch)
      {
        ++i;
        break;
      }
    }
    // In the absorbing fragment the initial rank has d*2^b choices.
    // The upper digit is supplied by the preceding cut, not read from tape.
    const Cut c = tail ? Cut { d, 1, precision, precision, pow2(precision) } : cut(v, d, p);
    packets.push_back({ start, i, v, c });
    st.lost += std::log2(double(v) * (tail ? 1 : d) / c.after) - c.returned;
    st.raw += h;
    st.back += c.returned;
    st.frontier = st.raw - st.back;
    st.pass += c.passive;
    st.maxPatch = std::max(st.maxPatch, W(c.returned - c.passive));
    // support = max over cuts of the absolute end of the last changed bit.
    st.support  = std::max(st.support, st.raw - st.back + c.returned - c.passive);
    d           = c.after;
  }
  st.finalD    = d;
  st.fragments = packets.size();
  st.decisions = symbols.size();
  st.frontier  = st.raw - st.back;
  st.extra     = st.support - st.frontier;
  // Reverse tape with infinite zero extension. A literal implementation is
  // used so tests can check the passive bits of every individual seam.
  Bytes reversed;
  reversed.reserve(st.support + p.b + 1);
  auto take = [&](U n) -> U
  {
    U x = 0;
    while (n--)
    {
      x <<= 1;
      if (!reversed.empty())
      {
        x |= reversed.back();
        reversed.pop_back();
      }
    }
    return x;
  };
  auto push = [&](U x, U n)
  {
    while (n--)
    {
      reversed.push_back(x & 1);
      x >>= 1;
    }
  };
  U label = 0;
  for (auto it = packets.rbegin(); it != packets.rend(); ++it)
  {
    const auto &f    = *it;
    const auto &c    = f.c;
    U           a    = c.returned - c.passive;
    U           head = take(a), tail = take(c.passive);
    W           pair = (W(label) << a) | head;
    const bool  last = st.terminal && it == packets.rbegin();
    U           z    = (U(pair / c.before) << c.passive) | lift(steps, f, tail, p.folded);
    if (last && p.shortEnd && c.passive < 31)
    {
      // Among the at most two valid lifts of w zeros, choose the one with
      // w+1 trailing zeros if possible. No per-path choice bit is sent.
      auto extended = f;
      ++extended.c.passive;
      U second = lift(steps, extended, 0, p.folded);
      if (second < f.end && second != z)
      {
        z          = second;
        st.flipped = 1;
      }
    }
    label = U(pair % c.before);
    require(z < f.end, "invalid lift");
    size_t mark = reversed.size();
    for (size_t j = f.last; j > f.first;)
    {
      auto t = steps[--j];
      push(z, t.shift);
      z = perm(t.offset + (z >> t.shift), t.volume, p.folded);
      require(z < t.volume, "rank overflow");
    }
    if (last)
    {
      label = z >> p.b;
      require(label < c.before, "tail entry overflow");
    }
    push(z, p.b);
    for (U j = 0; j < c.passive && mark + j < reversed.size(); j++)
    {
      require(reversed[mark + j] == ((tail >> j) & 1), "suffix mismatch");
    }
  }
  require(label == 0, "open initial cut");
  size_t trim = 0;
  while (trim < reversed.size() && !reversed[trim])
  {
    ++trim;
  }
  st.written = reversed.size() - trim;
  require(st.written <= st.support, "support bound");
  // One explicit stop bit permits Annex B byte transport and zero extension.
  st.physical = 8 * ((st.written + 8) / 8);
  Bytes bytes(st.physical / 8, 0);
  for (size_t j = 0; j < st.written; j++)
  {
    bytes[j / 8] |= reversed[reversed.size() - 1 - j] << (7 - j % 8);
  }
  bytes[st.written / 8] |= uint8_t(128 >> (st.written % 8));
  return { bytes, st };
}

template<class Model> Encoded assemble(Policy p, const Model &alloc, const Bytes &symbols)
{
  if (!p.absorb)
  {
    return attempt(p, alloc, symbols, ~W(0));
  }
  auto a     = attempt(p, alloc, symbols, ~W(0));
  // The first trial estimates the frontier after discharging the spill.
  W    guess = a.stats.frontier - lg(a.stats.finalD);
  W    bytes = std::max<W>(1, guess / 8 + U(!p.shortEnd));
  for (;;)
  {
    auto r = attempt(p, alloc, symbols, 8 * bytes);
    if (r.bytes.size() <= bytes)
    {
      if (r.bytes.size() < bytes)
      {
        r.bytes.back() ^= uint8_t(128 >> (r.stats.written % 8));
        r.bytes.resize(bytes, 0);
        r.bytes.back() = 1;
      }
      r.stats.physical = bytes * 8;
      return r;
    }
    ++bytes;
  }
}

inline Encoded encode(Policy p, const std::vector<Prob> &probs, const Bytes &symbols)
{
  require(probs.size() == symbols.size(), "event count mismatch");
  return assemble(p, Binary { probs }, symbols);
}

class Decoder
{
  Policy                  p;
  Bytes                   src;
  size_t                  bit = 0, length = 0;
  // Fixed 64-bit circular overlay. The last returned bits are re-read at
  // their original addresses. Only changed positions receive patch entries.
  std::array<size_t, 64>  stamp {};
  std::array<uint8_t, 64> change {};
  U                       d = 1, label = 0, volume = 0, rank = 0, used = 0;
  W                       frontier = 0, consumed = 0;
  bool                    tail = false;
  size_t                  high = 0;
  U                       take(U n)
  {
    U val = 0;
    while (n--)
    {
      U x = 0;
      if (stamp[bit % 64] == bit + 1)
      {
        x = change[bit % 64];
      }
      else if (bit < length)
      {
        x = (src[bit / 8] >> (7 - bit % 8)) & 1;
      }
      ++bit;
      val = (val << 1) | x;
    }
    return val;
  }
  void close()
  {
    if (tail)
    {
      // The last rank is the unique lift of zeros in the normalized core.
      require(rank < (p.shortEnd ? volume : pow2(p.b + lg(d))), "noncanonical tail rank");
      label = 0;
      used  = 0;
      return;
    }
    auto c = cut(volume, d, p);
    frontier += consumed;
    frontier -= c.returned;
    W pair = W(rank >> c.passive) * d + label;
    require(pair < c.span, "invalid unused rank");
    U a   = c.returned - c.passive;
    label = U(pair >> a);
    d     = c.after;
    high  = std::max(high, bit);
    require(bit >= c.returned && high - bit + c.returned < 64, "cut address overflow");
    bit -= c.returned;
    for (U j = 0; j < a; j++)
    {
      size_t adr       = bit + j;
      stamp[adr % 64]  = adr + 1;
      change[adr % 64] = (pair >> (a - 1 - j)) & 1;
    }
    used = 0;
  }

public:
  void init(Policy rule, const Bytes &data)
  {
    rule.check();
    *this = Decoder {};
    p     = rule;
    src   = data;
    require(!src.empty() && src.back(), "missing entropy stop");
    length = src.size() * 8 - 1 - __builtin_ctz(unsigned(src.back()));
  }
  template<class Locate> U readCell(Locate choose)
  {
    if (!used)
    {
      tail     = p.absorb && src.size() * 8 <= frontier + p.guard();
      volume   = pow2(p.b) * (tail ? d : 1);
      rank     = take(p.b) | (tail ? (label << p.b) : 0);
      consumed = p.b;
    }
    U pos    = perm(rank, volume, p.folded);
    U offset = 0, width = 0;
    U x = choose(volume, pos, offset, width);
    require(pos >= offset && pos - offset < width && width <= volume - offset, "invalid partition");
    U k = shifts(width, p.b + (tail ? lg(d) : 0));
    consumed += k;
    rank   = ((pos - offset) << k) | take(k);
    volume = width << k;
    ++used;
    if (!tail && (used == p.batch || (p.absorb && consumed >= p.b + p.batch)))
    {
      close();
    }
    return x;
  }
  U read(Prob q)
  {
    return readCell(
      [q](U v, U pos, U &off, U &width)
      {
        U f   = split(v, q);
        U x   = U(pos >= v - f);
        width = x ? f : v - f;
        off   = x ? v - f : 0;
        return x;
      });
  }
  void finish()
  {
    if (used)
    {
      close();
    }
    while (bit < std::max(length, high))
    {
      require(take(1) == 0, "nonzero trailer");
    }
    require(label == 0, "unfinished entropy");
  }
};
}   // namespace tape
