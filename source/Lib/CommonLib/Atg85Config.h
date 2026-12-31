#pragma once
// E8.5 CP1. 0 disables E8.5, 1 defaults to B, 2 defaults to H. Both nonzero builds decode both profiles.
#ifndef JVET_BJUT_ATG_E85
#if JVET_BJUT_ATG_E83 && JVET_BJUT_ATG_E82
#define JVET_BJUT_ATG_E85 1
#else
#define JVET_BJUT_ATG_E85 0
#endif
#endif
#if JVET_BJUT_ATG_E85 < 0 || JVET_BJUT_ATG_E85 > 2 || (JVET_BJUT_ATG_E85 && (!JVET_BJUT_ATG_E83 || !JVET_BJUT_ATG_E82))
#error "Invalid E8.5 profile or missing E8.2/E8.3 prerequisites"
#endif
namespace Atg85
{
inline constexpr char revision[]="CP1";
inline constexpr unsigned profiles=2;
inline constexpr unsigned marker=0xe850;
constexpr unsigned mark(unsigned m) {
  return JVET_BJUT_ATG_E85 && m>=7 && m<=6+profiles ? marker+(m-6) : 0;
}
constexpr unsigned fromMark(unsigned m) {
  return JVET_BJUT_ATG_E85 && m>marker && m<=marker+profiles ? 6+(m-marker) : 0;
}
}
