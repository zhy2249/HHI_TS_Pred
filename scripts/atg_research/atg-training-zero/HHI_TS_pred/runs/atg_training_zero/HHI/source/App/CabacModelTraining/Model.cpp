#include "Model.h"
#include "E10ModelWeights.inl"
#include <charconv>
#include <iomanip>
#include <iostream>
#include <sstream>

namespace cabacmodel {
namespace {
template<class T, size_t N, size_t D>
void unpack(Scores &out, const T (&data)[N][D])
{
  static_assert(D == 32 || D == 64);
  for (const auto &row : data)
    for (int i = 0; i < 64; ++i)
      out.push_back(int16_t(D == 64 ? int(row[i % D]) : ((int(row[i & 31]) >> (4 * (i >> 5))) & 15)));
}

// Declarations and sizes are part of v1. Neither C++ expressions nor
// preprocessor directives from user input are evaluated.
struct Block
{
  unsigned group;
  const char *name;
  unsigned first, count;
  bool isPacked;
};
constexpr Block blocks[] = {{1, "vrm", 0, 151, false}, {2, "w1", 0, 286, true},
                            {3, "joint4", 0, 292, true}, {3, "joint8", 292, 62, false}};
int packedValue(const Scores &row, size_t i, bool compact)
{
  const int a = row.at(i);
  if (!compact)
  {
    require(a >= -128 && a <= 127, "signed table overflow");
    return a;
  }
  const int b = row.at(i + 32);
  require(a >= 0 && b >= 0 && a < 16 && b < 16, "nibble overflow");
  return a | (b << 4);
}
} // namespace

Model::Model()
{
  unpack(group[0], e10weights::vrm);
  unpack(group[1], e10weights::w1);
  unpack(group[2], e10weights::joint4);
  unpack(group[2], e10weights::joint8);
  for (unsigned g = 1; g <= 3; ++g)
    require(weights(g).size() == tables(g) * 64, "compiled table count changed");
}

uint64_t Model::fingerprint(unsigned g) const
{
  uint64_t h = e10weights::seed(g);
  for (const Block &b : blocks)
    if (b.group == g)
      for (unsigned t = b.first; t < b.first + b.count; ++t)
        for (unsigned x = 0; x < (b.isPacked ? 32u : 64u); ++x)
          h = e10weights::appendByte(h, uint8_t(packedValue(weights(g), t * 64 + x, b.isPacked)));
  return h;
}

std::string Model::serialize() const
{
  std::ostringstream os;
  os << "// CabacModelTraining v1. Generated integer weights. Keep all three groups together.\n"
        "#pragma once\n#include <cstdint>\nnamespace e10weights {\n";
  for (const Block &b : blocks)
  {
    if (!b.first)
      os << "#if defined(CM_TRAINER) || JVET_BJUT_ATG_E10 == " << b.group << '\n';
    const unsigned width = b.isPacked ? 32 : 64;
    os << "alignas(64) static constexpr " << (b.isPacked ? "uint8_t " : "int8_t ")
       << b.name << '[' << b.count << "][" << width << "] = {\n";
    for (unsigned t = b.first; t < b.first + b.count; ++t)
    {
      os << "  {";
      for (unsigned x = 0; x < width; ++x)
      {
        if (x) os << ',';
        os << packedValue(weights(b.group), t * 64 + x, b.isPacked);
      }
      os << "},\n";
    }
    os << "};\n";
    if (b.first + b.count == tables(b.group)) os << "#endif\n";
  }
  os << "} // namespace e10weights\n";
  return os.str();
}

Model Model::read(const fs::path &path)
{
  require(fs::is_regular_file(path) && fs::file_size(path) <= 1024 * 1024, "invalid model file");
  std::ifstream file(path, std::ios::binary);
  std::string text, line;
  while (std::getline(file, line))
  {
    if (!line.empty() && line.back() == '\r') line.pop_back();
    text += line + '\n';
  }
  require(file.eof() && !file.bad(), "failed to read model");
  Model model;
  size_t pos = 0;
  for (const Block &b : blocks)
  {
    Scores &w = model.weights(b.group);
    for (unsigned t = b.first; t < b.first + b.count; ++t)
    {
      pos = text.find("\n  {", pos);
      require(pos != std::string::npos, "missing weight row");
      pos += 4;
      const unsigned width = b.isPacked ? 32 : 64;
      for (unsigned j = 0; j < width; ++j)
      {
        int value = 0;
        const auto r = std::from_chars(text.data() + pos, text.data() + text.size(), value);
        require(r.ec == std::errc{} && r.ptr < text.data() + text.size() &&
                *r.ptr == (j + 1 == width ? '}' : ','), "bad weight row");
        pos = size_t(r.ptr - text.data()) + 1;
        const unsigned idx = t * 64 + j;
        if (b.isPacked)
        {
          require(value >= 0 && value <= 255, "invalid packed value");
          w[idx] = int16_t(value & 15);
          w[idx + 32] = int16_t(value >> 4);
        }
        else
        {
          require(value >= -128 && value <= 127, "invalid signed value");
          w[idx] = int16_t(value);
        }
      }
    }
  }
  require(text == model.serialize(), "model must use canonical CabacModelTraining v1 layout");
  return model;
}

void Model::save(const fs::path &path) const
{
  Output out(path);
  out.file << serialize();
  out.file.flush();
  require(bool(out.file) && read(path.string() + ".part").group == group, "model round trip failed");
  out.commit();
}

std::string hexId(uint64_t v)
{
  std::ostringstream s;
  s << std::hex << std::uppercase << std::setfill('0') << std::setw(16) << v;
  return s.str();
}
void describe(const Model &model)
{
  for (unsigned g = 1; g <= 3; ++g)
  {
    uint64_t tag = model.fingerprint(g);
    std::cout << "group=" << g << " tables=" << tables(g) << " identity=0x"
              << hexId(e10weights::headerId(g,tag)).substr(12) << " weights=" << hexId(tag)
              << " extra_sps_bits=" << (tag == e10weights::original(g) ? 0 : 64) << '\n';
  }
}
} // namespace cabacmodel
