#pragma once

#include <cstdint>
#include <algorithm>

namespace AtgE4
{
// Frozen logits on directed transitions between regular CABAC decisions.
// A token is 2 + 2 * ctxId + bin. Zero denotes the start of a substream.
#include "AtgE4Table.inc"
inline int adjustment(unsigned key, uint16_t token)
{
  const uint32_t x = records[offsets[key] + token];
  const int value = int((x & 255u) ^ 128u) - 128;
  return (x >> 8) == key + 1 ? value : 0;
}

inline int delta(unsigned ctxId, uint64_t history, unsigned depth)
{
  const unsigned start = 4 * ctxId;
  int d = adjustment(start, uint16_t(history));
  if (depth >= 2) d += adjustment(start + 1, uint16_t(history >> 16));
  if (depth >= 3) d += adjustment(start + 2, uint16_t(history >> 32));
  if (depth >= 4) d += adjustment(start + 3, uint16_t(history >> 48));
  return std::min(48, std::max(-48, d));
}

inline unsigned row(unsigned original, unsigned ctxId, uint64_t history, unsigned depth)
{
  return odds[512 * (48 + delta(ctxId, history, depth)) + original];
}

inline uint64_t advance(uint64_t history, unsigned ctxId, unsigned bin)
{
  return (history << 16) | (2 + 2 * ctxId + bin);
}

inline unsigned lps(unsigned v, unsigned r)
{
  return ((v * std::min(r, 511u - r)) >> 9) + 1;
}
} // namespace AtgE4
