#pragma once
#include <array>
#include <cstdint>
namespace e101 {
constexpr unsigned familyOf(unsigned c)
{
  if (c < 10) return 0;
  if (c < 25) return 1;
  if (c < 28) return 2;
  if (c < 31) return 3;
  if (c < 41) return 4;
  if (c < 70) return 5;
  if (c < 107) return 6;
  if (c >= 109 && c < 167) return 7;
  if (c == 167) return 8;
  if ((c >= 168 && c < 175) || (c >= 1296 && c < 1299)) return 9;
  if ((c >= 711 && c < 833) || (c >= 1125 && c < 1203)) return 10;
  if ((c >= 175 && c < 179) || (c >= 833 && c < 837)) return 11;
  if ((c >= 179 && c < 269) || (c >= 445 && c < 535) || (c >= 837 && c < 927)) return 12;
  if ((c >= 269 && c < 445) || (c >= 535 && c < 711) || (c >= 927 && c < 1103)) return 13;
  if (c >= 1219 && c < 1226) return 14;
  if (c >= 1237 && c < 1259) return 15;
  if (c >= 1299 && c < 1307) return 16;
  if ((c >= 1307 && c < 1329) || (c >= 1103 && c < 1125)) return 17;
  if ((c >= 1205 && c < 1219) || (c >= 1269 && c < 1291) || c >= 1350) return 18;
  return 19;
}
inline constexpr auto families = []() {
  std::array<uint8_t, 1362> f{};
  for (unsigned i = 0; i < f.size(); ++i) f[i] = uint8_t(familyOf(i));
  return f;
}();
}

