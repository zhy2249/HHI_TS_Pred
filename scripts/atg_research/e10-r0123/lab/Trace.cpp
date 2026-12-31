#include "Trace.h"
#include <cmath>
#include <set>
#include <sstream>
#include <utility>

namespace cabacmodel {
namespace {
struct Reader
{
  std::ifstream f;
  uint64_t hash = initialChecksum;
  uint64_t seed, input;
  uint64_t get(unsigned count)
  {
    uint64_t value = 0;
    for (unsigned i = 0; i < count; ++i)
    {
      const int b = f.get();
      if (b == EOF) throw std::runtime_error("truncated trace");
      hash = e10weights::appendByte(hash, uint8_t(b));
      value |= uint64_t(b) << (i * 8);
    }
    return value;
  }
  Reader(const fs::path &path, unsigned group) : f(path, std::ios::binary)
  {
    require(bool(f), "cannot open trace: " + path.string());
    for (size_t i = 0; i < sizeof(magic) - 1; ++i)
      require(get(1) == uint8_t(magic[i]), "wrong trace format");
    require(get(8) == schema, "different feature/trace implementation");
    require(get(1) == group, "wrong collection group");
    seed = get(8);
    input = get(8);
  }
};
} // namespace

std::vector<Sample> manifest(const fs::path &path, unsigned group)
{
  std::ifstream f(path);
  require(bool(f), "cannot open manifest: " + path.string());
  std::vector<Sample> set;
  std::set<uint64_t> seen;
  std::string line;
  unsigned number = 0;
  while (std::getline(f, line))
  {
    ++number;
    if (!line.empty() && line.back() == '\r') line.pop_back();
    if (line.empty() || line[0] == '#') continue;
    try
    {
      std::istringstream row(line);
      std::string split, label, weight, file;
      std::getline(row, split, '\t');
      std::getline(row, label, '\t');
      std::getline(row, weight, '\t');
      std::getline(row, file);
      require((split == "train" || split == "valid" || split == "test") && !label.empty() &&
              !file.empty() && file.find('\t') == std::string::npos, "expected split, label, weight, trace (TSV)");
      size_t used = 0;
      const double w = std::stod(weight, &used);
      require(used == weight.size() && std::isfinite(w) && w > 0 && w <= 1e6, "invalid weight");
      const fs::path src = path.parent_path() / fs::path(file);
      Reader r(src, group);
      require(seen.insert(r.input).second, "duplicate input stream, including across splits");
      set.push_back({split, label, w, src, r.input, r.seed});
    }
    catch (const std::exception &e)
    {
      throw std::runtime_error("manifest line " + std::to_string(number) + ": " + e.what());
    }
  }
  require(!set.empty() && f.eof() && !f.bad(), "empty or unreadable manifest");
  return set;
}

void visit(const Sample &s, unsigned group, Visitor &visitor)
{
  try
  {
    Reader r(s.path, group);
    require(r.seed == s.seed && r.input == s.input, "trace changed");
    bool open = false, any = false;
    Bin bin{};
    for (;;)
    {
      const unsigned code = unsigned(r.get(1));
      if (code == doneTag)
      {
        const auto expected = r.hash;
        require(!open && any && r.get(8) == expected && r.f.peek() == EOF && !r.f.bad(),
                "bad checksum, missing termination or trailing data");
        return;
      }
      if (code == beginTag)
      {
        require(!open, "nested entropy substreams");
        open = true;
        visitor.start();
        continue;
      }
      if (!open) throw std::runtime_error("missing start");
      if (code == endTag)
      {
        const uint64_t ep = r.get(8);
        unsigned bytes = unsigned(r.get(4));
        require(ep <= uint64_t(UINT32_MAX) * 8 && bytes >= 2, "invalid end counts");
        visitor.finish(ep, bytes);
        open = false;
        continue;
      }
      if (code == alignTag) { visitor.align(); continue; }
      if (code == zeroTag) { visitor.nonterminal(); continue; }
      if (code > maxHits) throw std::runtime_error("invalid table count");
      const unsigned word = unsigned(r.get(2));
      bin.raw = word & 511;
      bin.truth = (word >> 9) & 1;
      bin.slot = int(word >> 10) - 1;
      bin.size = code;
      bin.predicted = unsigned(r.get(2));
      bin.bias = int(r.get(2));
      if (bin.bias >= 32768) bin.bias -= 65536;
      if (bin.predicted > 511 || bin.slot > 5 || (group != 2 && bin.slot != -1) ||
          (!code && (bin.bias || bin.slot != -1 || bin.raw != bin.predicted)))
        throw std::runtime_error("invalid regular event");
      for (unsigned i = 0; i < code; ++i)
      {
        Hit &h = bin.hits[i];
        h.index = uint16_t(r.get(2));
        h.scale = uint8_t(r.get(1));
        if (!legalScale(group, h.index / 64, h.scale)) throw std::runtime_error("bad address or scale");
      }
      visitor.regular(bin);
      any = true;
    }
  }
  catch (const std::exception &e) { throw std::runtime_error(s.path.string() + ": " + e.what()); }
}
} // namespace cabacmodel
