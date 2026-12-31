// Standard controls. The arithmetic coder uses inclusive endpoints and
// E1/E2/E3 renormalization. The byte rANS control uses 16-bit frequencies.
#pragma once
#include "geometry.hpp"
namespace tape
{
struct BitOut
{
  Bytes bytes;
  W     pos = 0;
  void  put(U v)
  {
    if (!(pos & 7))
    {
      bytes.push_back(0);
    }
    bytes.back() |= uint8_t(v << (7 - (pos & 7)));
    ++pos;
  }
  void add(U x, U n)
  {
    while (n--)
    {
      put((x >> n) & 1);
    }
  }
};
struct Arithmetic
{
  static constexpr U Half = 0x80000000u, Quarter = 0x40000000u;
  U                  lo = 0, hi = ~U(0), code = 0;
  W                  pending = 0, pos = 0, length = 0;
  Bytes              data;
  BitOut             out;
  U                  get()
  {
    W p = pos++;
    return p >= length ? 0 : (data[p / 8] >> (7 - p % 8)) & 1;
  }
  void emit(U x)
  {
    out.put(x);
    while (pending)
    {
      out.put(x ^ 1);
      --pending;
    }
  }
  void init(const Bytes &src)
  {
    *this = Arithmetic {};
    data  = src;
    require(!src.empty() && src.back(), "missing stop");
    length = src.size() * 8 - 1 - __builtin_ctz(unsigned(src.back()));
    for (int i = 0; i < 32; i++)
    {
      code = (code << 1) | get();
    }
  }
  template<bool reading> U process(Prob p, U bit)
  {
    W range = W(hi) - lo + 1;
    W f     = std::clamp<W>((range * p.f + p.n / 2) / p.n, 1, range - 1);
    U mid   = hi - U(f);
    if (reading)
    {
      bit = code > mid;
    }
    if (bit)
    {
      lo = mid + 1;
    }
    else
    {
      hi = mid;
    }
    for (;;)
    {
      if (hi < Half || lo >= Half)
      {
        if (!reading)
        {
          emit(lo >= Half);
        }
      }
      else if (lo >= Quarter && hi < Half + Quarter)
      {
        lo -= Quarter;
        hi -= Quarter;
        if (reading)
        {
          code -= Quarter;
        }
        else
        {
          ++pending;
        }
      }
      else
      {
        break;
      }
      lo <<= 1;
      hi = (hi << 1) | 1;
      if (reading)
      {
        code = (code << 1) | get();
      }
    }
    return bit;
  }
  U     read(Prob q) { return process<true>(q, 0); }
  Bytes encodeStream(const std::vector<Prob> &probs, const Bytes &bits, bool shortEnd)
  {
    for (size_t i = 0; i < bits.size(); i++)
    {
      process<false>(probs[i], bits[i]);
    }
    if (shortEnd)
    {
      // 1/2 is in the final normalized interval and is fixed by E3.
      // If the lower endpoint is zero with no pending bits, zero also works.
      if (lo || pending)
      {
        out.put(1);
      }
      else
      {
        while (out.pos && !(out.bytes[(out.pos - 1) / 8] & (128 >> ((out.pos - 1) % 8))))
        {
          --out.pos;
        }
        out.bytes.resize((out.pos + 7) / 8);
      }
    }
    else
    {
      ++pending;
      emit(lo >= Quarter);
    }
    out.put(1);
    return out.bytes;
  }
  void finish() { require(code >= lo && code <= hi, "invalid arithmetic interval"); }
};
struct Rans
{
  static constexpr U L     = 1u << 23;
  U                  state = L;
  Bytes              src;
  size_t             pos = 0;
  static U           one(Prob q)
  {
    require(65536 % q.n == 0, "rANS denominator");
    return q.f * (65536 / q.n);
  }
  Bytes encodeStream(const std::vector<Prob> &probs, const Bytes &bits)
  {
    Bytes bytes;
    for (size_t i = bits.size(); i > 0;)
    {
      --i;
      U f     = one(probs[i]);
      U width = bits[i] ? f : 65536 - f, offset = bits[i] ? 65536 - f : 0;
      while (state >= ((L >> 16) << 8) * width)
      {
        bytes.push_back(uint8_t(state));
        state >>= 8;
      }
      state = ((state / width) << 16) + (state % width) + offset;
    }
    // Store the initial decoder word with its MSB first.
    for (U i = 0; i < 4; i++)
    {
      bytes.push_back(uint8_t(state >> (8 * i)));
    }
    std::reverse(bytes.begin(), bytes.end());
    return bytes;
  }
  void init(const Bytes &data)
  {
    src   = data;
    state = 0;
    require(src.size() >= 4, "short ANS word");
    for (pos = 0; pos < 4; pos++)
    {
      state = (state << 8) + src[pos];
    }
    require(state >= L && state < (L << 8), "invalid ANS word");
  }
  U read(Prob q)
  {
    U left = 65536 - one(q), low = state & 65535;
    U x = low >= left;
    U f = x ? 65536 - left : left, bias = x ? left : 0;
    state = f * (state >> 16) + low - bias;
    while (state < L)
    {
      require(pos < src.size(), "truncated ANS");
      state = (state << 8) + src[pos++];
    }
    return x;
  }
  void finish() { require(state == L && pos == src.size(), "invalid ANS end"); }
};
}   // namespace tape
