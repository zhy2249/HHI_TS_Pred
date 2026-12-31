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
// E4.2: one control bit for each disjoint target family, 1 means use the
// Current row. History always sees the same original tokens in every profile.
inline unsigned family(unsigned c)
{
  if (1219 <= c && c < 1226) return 1; // LFNST
  if ((175 <= c && c < 179) || (711 <= c && c < 789) ||
      (833 <= c && c < 837) || (1125 <= c && c < 1203)) return 2; // LastX/Y, SigCoeffGroup
  if (1299 <= c && c < 1307) return 4; // SignPredFlag
  return 8;
}

// The byte-aligned payload ends with a one followed by zero to seven zero bits.
// Its four immediately preceding bits are the selector, independent of its length.
inline unsigned tag(const uint8_t *p, unsigned size)
{
  if (size < 2 || p[size-1] == 0) return 16;
  unsigned suffix = (unsigned(p[size-2]) << 8) | p[size-1];
  while (!(suffix & 1)) suffix >>= 1;
  return (suffix >> 1) & 15;
}

// Move to the largest odd point of the requested colour. No arithmetic
// register or alignment count needs to be written to the stream.
inline bool mark(uint8_t *p, unsigned size, unsigned selector)
{
  unsigned old = tag(p, size);
  if (old > 15 || selector > 15) return false;
  unsigned stop = unsigned(p[size-1]) & (0u - unsigned(p[size-1]));
  unsigned sub = 2 * stop * ((old + 16 - selector) & 15);
  for (unsigned j = size; sub && j; )
  {
    unsigned x = p[--j];
    p[j] = uint8_t(x - sub);
    sub = (sub >> 8) + unsigned(x < (sub & 255));
  }
  return sub == 0 && tag(p, size) == selector;
}

inline unsigned onWire(const uint8_t *p, unsigned size)
{
  unsigned total = size, zeros = 0;
  for (unsigned i = 0; i < size; i++)
  {
    if (zeros == 2 && p[i] <= 3) { total++; zeros = 0; }
    zeros = p[i] ? 0 : zeros + 1;
  }
  return total;
}
} // namespace AtgE4
