#pragma once
#include <cstdint>

// This is an experiment discriminator, not an authentication mechanism.
namespace e10weights {
constexpr uint64_t seed(unsigned group) { return 14695981039346656037ULL ^ group; }
constexpr uint64_t appendByte(uint64_t h, uint8_t v) { return (h ^ v) * 1099511628211ULL; }
template<class Table> constexpr uint64_t hashRows(uint64_t h, const Table &table)
{
  for (const auto &row : table)
    for (auto value : row)
      h = appendByte(h, uint8_t(value));
  return h;
}
constexpr uint64_t original(unsigned group)
{
  return group == 1 ? 0x121a64b76ed1e84eULL : group == 2 ? 0x0d4cd5feb39cc732ULL : 0xdc2ace282a7addeeULL;
}
constexpr unsigned headerId(unsigned group, uint64_t fingerprint)
{
  if (fingerprint != original(group)) return 0xC710u + group;
  return group == 1 ? 0xA301u : group == 2 ? 0x5D01u : 0xB501u;
}
} // namespace e10weights
