#pragma once
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <stdexcept>
#include <string>
#include "E10ModelFingerprint.h"

namespace cabacmodel {
namespace fs = std::filesystem;
constexpr char magic[] = "CMTRACE1";
constexpr unsigned maxHits = 32;
constexpr uint8_t beginTag = 250, alignTag = 251, zeroTag = 252, endTag = 253, doneTag = 254;
constexpr uint64_t schema = CM_SCHEMA;
constexpr uint64_t initialChecksum = 14695981039346656037ULL;

inline void require(bool ok, const std::string &what)
{
  if (!ok) throw std::runtime_error(what);
}
inline unsigned tables(unsigned group)
{
  if (group < 1 || group > 3) throw std::runtime_error("group must be 1, 2 or 3");
  return group == 1 ? 151 : group == 2 ? 286 : 354;
}
inline bool packed(unsigned group, unsigned table)
{
  return group == 2 || (group == 3 && table < 292);
}
inline bool legalScale(unsigned group, unsigned table, unsigned scale)
{
  return table < tables(group) &&
         (scale == 1 || (packed(group, table) && (scale == 2 || scale == 4 || scale == 8)));
}
struct Hit
{
  uint16_t index; // 64 * table + six-bit address
  uint8_t scale;
};
inline uint64_t inputId(const fs::path &path)
{
  std::ifstream file(path, std::ios::binary);
  require(bool(file), "cannot read " + path.string());
  uint64_t h = initialChecksum;
  char block[32768];
  while (file.read(block, sizeof(block)) || file.gcount())
    for (std::streamsize i = 0; i < file.gcount(); ++i)
      h = e10weights::appendByte(h, uint8_t(block[i]));
  require(file.eof() && !file.bad(), "input read failed");
  return h;
}

// No implicit overwrites. Only publish a completed file in an existing directory.
class Output
{
  fs::path dest;
  fs::path temp;
  bool committed = false;
public:
  std::ofstream file;
  explicit Output(const fs::path &p) : dest(p), temp(p.string() + ".part")
  {
    require(!dest.empty() && !fs::exists(dest) && !fs::exists(temp) &&
            !fs::is_symlink(dest) && !fs::is_symlink(temp), "output or staging file exists: " + p.string());
    file.open(temp, std::ios::binary);
    require(bool(file), "cannot create " + temp.string());
  }
  void commit()
  {
    file.close();
    require(bool(file) && !fs::exists(dest), "write failed or destination changed");
    fs::rename(temp, dest);
    committed = true;
  }
  ~Output()
  {
    if (!committed)
    {
      file.close();
      std::error_code ignored;
      fs::remove(temp, ignored);
    }
  }
};
} // namespace cabacmodel
