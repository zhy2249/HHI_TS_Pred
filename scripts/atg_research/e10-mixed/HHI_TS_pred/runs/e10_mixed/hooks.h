#pragma once
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <algorithm>
namespace mixlab {
struct Trial {
 int16_t delta;
 uint16_t raw, predicted, ctx;
 uint8_t g,y,n,flag[8],code[42];
};
extern Trial t;
inline unsigned hit(unsigned x) {
 if(x>=64 || t.n>=42)std::abort();
 t.code[t.n++]=uint8_t(x);return x;
}
inline int record(int delta){t.delta=int16_t(delta);return delta;}
}
