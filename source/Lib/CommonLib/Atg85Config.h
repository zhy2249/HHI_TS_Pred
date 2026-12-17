#pragma once
// CP3: 0 off, 1 B, 2 H, 3 S, 4 T (default), 5 M. All enabled builds decode all five.
#ifndef JVET_BJUT_ATG_E85
#if JVET_BJUT_ATG_E83 && JVET_BJUT_ATG_E82
#define JVET_BJUT_ATG_E85 4
#else
#define JVET_BJUT_ATG_E85 0
#endif
#endif
#if JVET_BJUT_ATG_E85 < 0 || JVET_BJUT_ATG_E85 > 5 || (JVET_BJUT_ATG_E85 && (!JVET_BJUT_ATG_E83 || !JVET_BJUT_ATG_E82))
#error "Invalid E8.5 profile or missing E8.2/E8.3 prerequisites"
#endif
namespace Atg85
{
inline constexpr char revision[]="CP3";
inline constexpr unsigned profiles=5;
inline constexpr unsigned marker=0xe850;
constexpr unsigned mark(unsigned m) {
  return JVET_BJUT_ATG_E85 && m>=7 && m<=6+profiles ? marker+(m-6) : 0;
}
constexpr unsigned fromMark(unsigned m) {
  return JVET_BJUT_ATG_E85 && m>marker && m<=marker+profiles ? 6+(m-marker) : 0;
}
}
#ifndef JVET_BJUT_ATG_E9
#if JVET_BJUT_ATG_E85
#define JVET_BJUT_ATG_E9 18
#else
#define JVET_BJUT_ATG_E9 0
#endif
#endif
#if JVET_BJUT_ATG_E9 < 0 || JVET_BJUT_ATG_E9 > 38 || (JVET_BJUT_ATG_E9 && !JVET_BJUT_ATG_E85)
#error "E9 needs a supported profile and an enabled E8.5 pipeline"
#endif
namespace Atg9 {
inline constexpr unsigned profiles=38;
inline constexpr unsigned first=12;
inline constexpr unsigned marker=0xe911;
inline constexpr unsigned limit=JVET_BJUT_ATG_E9 ? first+profiles-1 : (JVET_BJUT_ATG_E85 ? 6u+Atg85::profiles : JVET_BJUT_ATG_E83 ? 6u : 4u);
inline constexpr char revision[]="S17";
constexpr unsigned mark(unsigned m){return JVET_BJUT_ATG_E9 && m>=first && m<=limit ? marker+m-first : 0;}
constexpr unsigned fromMark(unsigned v){return JVET_BJUT_ATG_E9 && v>=marker && v<marker+profiles ? first+v-marker : 0;}
}

