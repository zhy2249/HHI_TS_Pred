#pragma once
#include "lab.hpp"
struct Fact16 {
 uint16_t ctx,m,qPeak,qMerge,qPlain;
 States state;
 uint16_t mask;
 uint8_t kind,step,plane,inter,level,width,height,truth;
};
static_assert(sizeof(Fact16)==32);
