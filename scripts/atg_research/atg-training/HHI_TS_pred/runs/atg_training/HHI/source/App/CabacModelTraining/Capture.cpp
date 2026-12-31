#include "CommonLib/CommonDef.h"
#include "E10ModelWeights.inl"
#include "Capture.h"
#include "Format.h"
#include <array>
#include <iostream>
#include <memory>

#if !JVET_BJUT_ATG_E10
#error CabacModelCollect requires JVET_BJUT_ATG_E10 1, 2 or 3 in TypeDef.h
#endif

namespace cabacmodel {
namespace {
struct Writer
{
  Output out;
  uint64_t checksum = initialChecksum;
  uint64_t bins = 0, active = 0, adjustments = 0, ep = 0, streams = 0;
  unsigned offset = 0;
  bool open = false, scored = false;
  int score = 0;
  unsigned length = 0;
  std::array<Hit, maxHits> hits{};
  explicit Writer(const char *path) : out(path) {}
  void write(uint64_t v, int n)
  {
    for (int i = 0; i < n; ++i, v >>= 8)
    {
      out.file.put(char(uint8_t(v)));
      checksum = e10weights::appendByte(checksum, uint8_t(v));
    }
  }
};
std::unique_ptr<Writer> writer;

int original(unsigned table, unsigned x)
{
#if JVET_BJUT_ATG_E10 == 1
  return e10weights::vrm[table][x];
#else
#if JVET_BJUT_ATG_E10 == 2
  const auto value = e10weights::w1[table][x & 31];
#else
  if (table >= 292) return e10weights::joint8[table - 292][x];
  const auto value = e10weights::joint4[table][x & 31];
#endif
  return (value >> (4 * (x >> 5))) & 15;
#endif
}
} // namespace

void openTrace(const char *input, const char *out)
{
  require(!writer, "only one active collection per process");
  const auto id = inputId(input);
  writer = std::make_unique<Writer>(out);
  for (size_t i = 0; i < sizeof(magic) - 1; ++i) writer->write(magic[i], 1);
  writer->write(schema, 8);
  writer->write(e10::profile, 1);
  writer->write(e10::modelFingerprint, 8);
  writer->write(id, 8);
}
void start(unsigned byteLocation)
{
  Writer &w = *writer;
  require(!w.open, "overlapping entropy substreams");
  w.open = true;
  w.offset = byteLocation;
  w.ep = 0;
  w.write(beginTag, 1);
}
void finish(unsigned byteLocation)
{
  Writer &w = *writer;
  require(w.open && !w.length && !w.scored && byteLocation >= w.offset, "incomplete entropy substream");
  w.open = false;
  ++w.streams;
  w.write(endTag, 1);
  w.write(w.ep, 8);
  w.write(byteLocation - w.offset, 4);
}
void align() { writer->write(alignTag, 1); }
void nonterminal() { writer->write(zeroTag, 1); }
void bypass(unsigned n) { writer->ep += n; }

void address(unsigned table, unsigned x, unsigned scale)
{
  Writer &w = *writer;
  if (w.length >= maxHits || x >= 64 || !legalScale(e10::profile, table, scale))
    throw std::runtime_error("invalid table access");
  w.hits[w.length++] = {uint16_t(64 * table + x), uint8_t(scale)};
}
int recordScore(int score)
{
  writer->score = score;
  writer->scored = true;
  return score;
}
void regular(unsigned raw, unsigned predicted, unsigned truth, int slot)
{
  Writer &w = *writer;
  if (!w.open || w.scored != (w.length > 0) || raw > 511 || predicted > 511 || truth > 1 ||
      slot < -1 || slot > 5 || (!w.length && (slot != -1 || raw != predicted)))
    throw std::runtime_error("inconsistent model invocation");
  int bias = w.scored ? w.score : 0;
  for (unsigned i = 0; i < w.length; ++i)
  {
    const Hit &h = w.hits[i];
    bias -= h.scale * original(h.index / 64, h.index % 64);
  }
  if (bias < -32768 || bias > 32767) throw std::runtime_error("score offset overflow");
  w.write(w.length, 1);
  w.write(raw | (truth << 9) | (unsigned(slot + 1) << 10), 2);
  w.write(predicted, 2);
  w.write(uint16_t(bias), 2);
  for (unsigned i = 0; i < w.length; ++i)
  {
    w.write(w.hits[i].index, 2);
    w.write(w.hits[i].scale, 1);
  }
  ++w.bins;
  w.active += w.length != 0;
  w.adjustments += slot >= 0;
  w.length = 0;
  w.scored = false;
}
void closeTrace()
{
  Writer &w = *writer;
  require(!w.open && w.streams && w.bins, "no complete substreams");
  w.write(doneTag, 1);
  w.write(w.checksum, 8);
  w.out.commit();
  std::cout << "CabacModelCollect group=" << e10::profile << " substreams=" << w.streams
            << " bins=" << w.bins << " scored=" << w.active << " feedback=" << w.adjustments << '\n';
  writer.reset();
}
} // namespace cabacmodel
