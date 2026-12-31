#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <stdexcept>

#include "profiles.hpp"
namespace geom
{
using Byte   = uint8_t;
using Buffer = std::vector<Byte>;
static Reader             engine;
static Profile            selected {};
static unsigned           shadow = 510;
static const char        *mode   = std::getenv("GEOM_MODE");
static const char        *trace  = std::getenv("GEOM_DIR");
static int                index  = 0;
static std::vector<Event> events;
inline bool               reading() { return mode && std::strcmp(mode, "read") == 0; }
inline void               demand(bool ok, const char *why)
{
  if (!ok)
  {
    throw std::runtime_error(why);
  }
}
inline void dump(const std::string &ext, const void *p, size_t n)
{
  if (!trace)
  {
    return;
  }
  std::string name = std::string(trace) + "/" + std::to_string(index) + ext;
  FILE       *f    = std::fopen(name.c_str(), "wb");
  demand(f && std::fwrite(p, 1, n, f) == n && std::fclose(f) == 0, "write failed");
}
inline void unsupported() { demand(!mode, "unsupported align"); }
inline bool begin(const Buffer &src)
{
  if (!mode)
  {
    return false;
  }
  if (reading())
  {
    demand(src.size() >= 2 && src[0] >= 0xb0 && src[0] - 0xb0 < std::size(profiles), "invalid coding profile");
    selected = profiles[src[0] - 0xb0];
    engine.init(selected, Buffer(src.begin() + 1, src.end()));
    shadow = 510;
    return true;
  }
  demand(std::strcmp(mode, "capture") == 0, "expected GEOM_MODE=capture");
  demand(trace && *trace && events.empty(), "invalid capture path");
  dump(".rbsp", src.data(), src.size());
  return false;
}
inline bool end()
{
  if (reading())
  {
    engine.finish();
  }
  if (mode)
  {
    dump(".ev", events.data(), events.size() * sizeof(Event));
    events.clear();
    ++index;
  }
  return reading();
}
inline void record(unsigned ctx, unsigned state, unsigned bit, unsigned range, unsigned lps)
{
  if (mode)
  {
    demand(state < 32768 && ctx < EP && lps > 0 && lps < range, "invalid probability");
    events.push_back({ uint16_t(ctx), uint16_t(state), uint16_t(range), uint8_t(lps), uint8_t(bit) });
  }
}
inline void recordEP(unsigned value, unsigned n)
{
  if (mode)
  {
    while (n--)
    {
      events.push_back({ EP, 0, 0, 0, uint8_t(value >> n & 1) });
    }
  }
}
inline void recordTerm(unsigned value, unsigned range)
{
  if (mode)
  {
    events.push_back({ TRM, 0, uint16_t(range), 2, uint8_t(value) });
  }
}
inline unsigned readBin(unsigned id, unsigned state)
{
  unsigned bit = engine.read(probability(selected.law, id, state, shadow));
  if (trace)
  {
    record(id, state, bit, shadow, lps(state, shadow));
  }
  shadow = nextRange(state, shadow, bit);
  return bit;
}
inline unsigned ep(unsigned n)
{
  demand(n <= 32, "invalid bypass width");
  unsigned value = 0;
  for (unsigned i = 0; i < n; i++)
  {
    value = (value << 1) | engine.read({ 1, 2 });
  }
  if (trace)
  {
    recordEP(value, n);
  }
  return value;
}
inline unsigned term()
{
  unsigned value = selected.term ? engine.read({ 2, shadow }) : 1;
  if (trace)
  {
    recordTerm(value, shadow);
  }
  demand(value == 1, "invalid termination");
  return value;
}
}   // namespace geom
