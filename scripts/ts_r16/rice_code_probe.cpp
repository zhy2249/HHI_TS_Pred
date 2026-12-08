#include "DecoderLib/BinDecoder.h"
#include "EncoderLib/BinEncoder.h"
#include <array>
#include <iostream>
#include <vector>

namespace
{
enum Policy { Parent, Lower, Adaptive, BypassUp, RegularDown, Count };
struct Symbol { unsigned k = 0, bits = 0; uint64_t word = 0; };
struct Record
{
  bool group;
  unsigned rice, range, cut, value, observed;
  int difference = 0;
  std::array<Symbol, Count> symbols{};
};

unsigned length(BitEstimator_Std &estimator, unsigned value, unsigned rice, unsigned range)
{
  estimator.resetBits();
  estimator.encodeRemAbsEP(value, rice, COEF_REMAIN_BIN_REDUCTION, range);
  return static_cast<unsigned>(estimator.getEstFracBits() >> SCALE_BITS);
}

struct History
{
  unsigned cut = 11;
  int difference = 0;
  unsigned select(Policy policy, const Record &r)
  {
    if (cut != r.cut) { cut = r.cut; difference = 0; }
    const unsigned lower = r.rice == 0 ? 0 : r.rice-1;
    switch (policy)
    {
    case Lower: return lower;
    case Adaptive: return difference < 0 ? lower : r.rice;
    case BypassUp: return r.cut == 0 && r.rice == 1 && r.range >= 2 ? 2 : r.rice;
    case RegularDown: return r.cut != 0 && r.rice == 1 ? 0 : r.rice;
    default: return r.rice;
    }
  }
  void update(unsigned parent, unsigned lower) { difference += int(lower) - int(parent); }
};

// Package only the captured remainder events. Each decoder chooses k before
// reading the symbol and receives group geometry from the original capture.
bool roundtrip(std::vector<Record> &records, Policy policy)
{
  BitEstimator_Std price;
  OutputBitstream packed;
  BinEncoder_Std writer;
  writer.init(&packed);
  writer.start();
  History enc;
  for (const Record &r : records)
  {
    if (r.group) { enc = {}; continue; }
    const unsigned lower = r.rice == 0 ? 0 : r.rice-1;
    const unsigned chosen = enc.select(policy,r);
    const unsigned parentBits = length(price,r.value,r.rice,r.range);
    if (parentBits != r.observed) { return false; }
    writer.encodeRemAbsEP(r.value,chosen,COEF_REMAIN_BIN_REDUCTION,r.range);
    enc.update(parentBits,length(price,r.value,lower,r.range));
  }
  writer.encodeBinTrm(1);
  writer.finish();
  packed.writeByteAlignment();

  InputBitstream raw;
  raw.getFifo()=packed.getFifo();
  BinDecoder_Std reader;
  reader.init(&raw);
  reader.start();
  History dec;
  for (Record &r : records)
  {
    if (r.group) { dec = {}; continue; }
    const unsigned chosen = dec.select(policy,r);
    TsAudit::Native trace;
    reader.tsAudit = &trace;
    const unsigned actual = reader.decodeRemAbsEP(chosen,COEF_REMAIN_BIN_REDUCTION,r.range);
    reader.tsAudit = nullptr;
    const unsigned bits = length(price,actual,chosen,r.range);
    if (actual != r.value || bits != trace.events.size() || bits > 32) { return false; }
    uint64_t word = 0;
    for (const auto &bin : trace.events)
    {
      if (bin.id != -1 || bin.value > 1) { return false; }
      word = 2*word + bin.value;
    }
    r.symbols[policy] = {chosen,bits,word};
    r.difference = dec.difference;
    dec.update(r.observed,length(price,actual,r.rice == 0 ? 0 : r.rice-1,r.range));
  }
  if (!reader.decodeBinTrm()) { return false; }
  reader.finish();
  std::cout << "packed " << int(policy) << ' ' << packed.getFifo().size() << '\n';
  return true;
}
}

int main()
{
  std::vector<Record> records;
  unsigned rice=0,range=0;
  char type;
  while (std::cin >> type)
  {
    if (type == 'g')
    {
      if (!(std::cin >> rice >> range) || range < 1 || range > 15 || rice > range) { return 1; }
      records.push_back({true,rice,range,0,0,0});
      continue;
    }
    unsigned cut,prefix,value,observed;
    if (type != 'r' || !(std::cin >> cut >> prefix >> value >> observed) || range == 0 ||
        (cut != 0 && cut != 2 && cut != 10) || value > (1u << range)) { return 2; }
    records.push_back({false,rice,range,cut,value,observed});
  }
  if (!std::cin.eof() || records.empty()) { return 3; }
  for (auto policy : {Parent,Lower,Adaptive,BypassUp,RegularDown})
  {
    if (!roundtrip(records,policy)) { return 4; }
  }
  for (const Record &r : records)
  {
    if (r.group) { std::cout << "g " << r.rice << ' ' << r.range << '\n'; continue; }
    std::cout << "r " << r.cut << ' ' << r.value << ' ' << r.observed << ' ' << r.difference;
    for (const auto &s : r.symbols) { std::cout << ' ' << s.k << ' ' << s.bits << ' ' << s.word; }
    std::cout << '\n';
  }
}
