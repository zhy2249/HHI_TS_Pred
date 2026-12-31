#pragma once
// Shared by the deployed probability engine and the offline integer replay.
#include <algorithm>
#include <cstdint>

#if defined(CM_TRAINER) || JVET_BJUT_ATG_E10 == 1 || JVET_BJUT_ATG_E10 == 3
// An exact integer realization of the 97 x 512 frozen odds map.
// For x=2*r+1 and y=1024-x, each pair satisfies
//   q/(512-q) * y/x <= num/den < (q+1)/(511-q) * y/x
// simultaneously for all 512 target entries (upper endpoint infinite at 511).
// Largest numerator or denominator 3525. The shift fits in uint32_t.
namespace e10 {
namespace {
struct Ratio { uint16_t num, den; };
constexpr Ratio oddsRatio[97] = {
  {1,8}, {50,383}, {122,895}, {40,281}, {524,3525}, {43,277}, {148,913}, {151,892},
  {67,379}, {187,1013}, {139,721}, {61,303}, {366,1741}, {137,624}, {58,253}, {79,330},
  {1,4}, {59,226}, {214,785}, {80,281}, {11,37}, {86,277}, {225,694}, {410,1211},
  {64,181}, {223,604}, {187,485}, {31,77}, {325,773}, {245,558}, {105,229}, {79,165},
  {1,2}, {401,768}, {247,453}, {160,281}, {22,37}, {95,153}, {83,128}, {216,319},
  {169,239}, {223,302}, {155,201}, {215,267}, {37,44}, {245,279}, {221,241}, {384,401},
  {1,1}, {401,384}, {241,221}, {279,245}, {44,37}, {267,215}, {201,155}, {302,223},
  {239,169}, {319,216}, {128,83}, {153,95}, {37,22}, {281,160}, {453,247}, {768,401},
  {2,1}, {165,79}, {229,105}, {558,245}, {773,325}, {77,31}, {485,187}, {604,223},
  {181,64}, {1211,410}, {694,225}, {277,86}, {37,11}, {281,80}, {785,214}, {226,59},
  {4,1}, {330,79}, {253,58}, {624,137}, {1741,366}, {303,61}, {721,139}, {1013,187},
  {379,67}, {892,151}, {913,148}, {277,43}, {3525,524}, {281,40}, {895,122}, {383,50},
  {8,1},
};
inline unsigned oddsRow(unsigned raw, int state)
{
  if (state == 48) return raw;
  const auto &p = oddsRatio[state];
  const uint32_t x = (2 * raw + 1) * p.num;
  const uint32_t y = (1023 - 2 * raw) * p.den;
  return (x << 9) / (x + y);
}
}
} // namespace e10
#endif

#if defined(CM_TRAINER) || JVET_BJUT_ATG_E10 == 2
namespace e10 {
inline int floor2(int v,int n){return v>=0?v>>n:-1-((-1-v)>>n);}
// Linear interpolation of the Fisher velocity and its directional curvature.
// Both multipliers depend on the same input; the second never consumes the first.
inline int parallel(int r,int d){
    int k=std::min(2*r+1,1023-2*r);
    int a=std::max(0,k-128),b=std::max(0,k-256),c=std::max(0,k-384);
    int v=7*k-2*(a+b+c);
    int t=21*k-18*a-12*b-6*c;
    int h=std::clamp(d,-96,96);
    int x=h<0?-h:h;
    int bend=std::max(x-16,0)+std::max(x-48,0);
    int delta=(8*v)*h+(r<256?t:-t)*bend;
    return r+floor2(delta+4096-(h>0),13);
}
}
namespace e10 {
struct Moment{
 int16_t b=0,w=0,sum=0,dot=0;
 uint8_t n=0;
 inline int restore(int d) const{
    return d+floor2(32*int(b)+int(w)*std::clamp(d,-24,24)+512,10);
 }
 inline void observe(int z,int q,int y){
    if(n==15){
        b+=floor2(sum-int(b)+128,8);w+=floor2(dot-int(w)+128,8);
        sum=dot=0;n=0;
    }else{
        int e=1024*y-2*q-1;
        sum+=e;dot+=floor2(z*e,4);++n;
    }
 }
};
static_assert(sizeof(Moment)==10);
}
#endif
