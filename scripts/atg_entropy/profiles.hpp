#pragma once
#include "geometry.hpp"
#include "reference.hpp"
namespace geom
{
using namespace tape;
struct Event
{
  uint16_t ctx, state, range;
  uint8_t  lps, bit;
};
static_assert(sizeof(Event) == 8);
constexpr U EP = 65534, TRM = 65535, WHOLE = 0x7fffffffu;
enum Law
{
  ExactRange,
  State9,
  State15
};
enum Kind
{
  Geo,
  AC,
  ANS,
  Mid
};
struct Profile
{
  const char *id;
  Law         law;
  bool        term;
  Policy      policy;
  Kind        kind = Geo;
};
// Code point 0xb0 + index is in each VCL substream. There is no trace input.
inline constexpr Profile profiles[] = {
  { "ac32", State15, false, {}, AC },
  { "rans32", State15, false, {}, ANS },
  { "ac32-eq", ExactRange, true, {}, AC },
  { "ac32-q9", State9, true, {}, AC },
  { "ac32-trm", State15, true, {}, AC },
  { "absorb-linear", State15, false, { 20, 10, 128, 10, false, true } },
  { "absorb-trm", State15, true, { 20, 10, 128, 10, true, true } },
  { "absorb-q9", State9, true, { 20, 10, 128, 10, true, true } },
  { "q15-absorb", State15, false, { 20, 10, 128, 10, true, true } },
  { "eq-absorb", ExactRange, true, { 20, 10, 128, 10, true, true } },
  { "eq-full", ExactRange, true, { 20, 0, WHOLE, 20, true } },
  { "eq-pool", ExactRange, true, { 20, 10, 128, 10, true } },
  { "q9-pool", State9, true, { 20, 10, 128, 10, true } },
  { "q15-pool-trm", State15, true, { 20, 10, 128, 10, true } },
  { "q15-flat", State15, false, { 20, 0, 128, 20, true } },
  { "q15-pool", State15, false, { 20, 10, 128, 10, true } },
  { "q15-wide", State15, false, { 20, 10, 128, 0, true } },
  { "q15-interval", State15, false, { 20, 10, 128, 10, false } },
  { "q15-full", State15, false, { 20, 0, WHOLE, 20, true } },
  { "q15-pool512", State15, false, { 20, 10, 512, 10, true } },
  { "q15-small", State15, false, { 10, 5, 128, 5, true } },
  { "ac32-mid", State15, false, {}, Mid },
  { "q15-lift", State15, false, { 20, 10, 128, 10, true, true, true } },
  { "q15-lift-linear", State15, false, { 20, 10, 128, 10, false, true, true } },
  { "eq-lift", ExactRange, true, { 20, 10, 128, 10, true, true, true } },
  { "eq-mid", ExactRange, true, {}, Mid },
};
inline U lps(U s, U range) { return ((range * (((s & 16384) ? (32767 - s) : s) >> 6)) >> 9) + 1; }
inline U nextRange(U s, U range, U bit)
{
  U l = lps(s, range);
  if ((s >> 14) == bit)
  {
    range -= l;
    return range < 256 ? 2 * range : range;
  }
  return l << std::min(6u, 8 - lg(l));
}
inline Prob probability(Law law, U ctx, U s, U range)
{
  if (ctx == TRM)
  {
    return { 2, range };
  }
  if (ctx == EP)
  {
    return { 1, 2 };
  }
  if (law == State15)
  {
    return { 2 * s + 1, 65536 };
  }
  if (law == State9)
  {
    return { 2 * (s >> 6) + 1, 1024 };
  }
  U l = lps(s, range);
  return { s >> 14 ? range - l : l, range };
}
}   // namespace geom

namespace geom
{
struct Reader
{
  Decoder    entropy;
  Arithmetic ac;
  Rans       ans;
  Kind       kind = Geo;
  void       init(Profile p, const Bytes &payload)
  {
    *this = Reader {};
    kind  = p.kind;
    if (kind == AC || kind == Mid)
    {
      ac.init(payload);
    }
    else if (kind == ANS)
    {
      Bytes data = payload;
      if (!data.empty() && data.back() == 0x80)
      {
        data.pop_back();
      }
      ans.init(data);
    }
    else
    {
      entropy.init(p.policy, payload);
    }
  }
  U read(Prob q)
  {
    if (kind == AC || kind == Mid)
    {
      return ac.read(q);
    }
    if (kind == ANS)
    {
      return ans.read(q);
    }
    return entropy.read(q);
  }
  void finish()
  {
    if (kind == AC || kind == Mid)
    {
      ac.finish();
    }
    else if (kind == ANS)
    {
      ans.finish();
    }
    else
    {
      entropy.finish();
    }
  }
};
inline Encoded pack(Profile p, const std::vector<Prob> &probs, const Bytes &bits)
{
  if (p.kind == Geo)
  {
    return encode(p.policy, probs, bits);
  }
  Stats st;
  st.decisions = bits.size();
  st.fragments = 1;
  for (size_t j = 0; j < bits.size(); ++j)
  {
    Prob q = probs[j];
    st.ideal -= std::log2(double(bits[j] ? q.f : q.n - q.f) / q.n);
  }
  Bytes out;
  if (p.kind == AC || p.kind == Mid)
  {
    Arithmetic ac;
    out        = ac.encodeStream(probs, bits, p.kind == Mid);
    st.written = ac.out.pos - 1;
  }
  else
  {
    Rans ans;
    out        = ans.encodeStream(probs, bits);
    st.written = 8 * out.size();
    if (out.back() == 0 || out.back() == 0x80)
    {
      out.push_back(0x80);
    }
  }
  st.physical = 8 * out.size();
  return { out, st };
}
}   // namespace geom
