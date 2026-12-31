#pragma once
#include <cstdint>
struct Side {
 uint16_t line;
 uint8_t flag,layer;
 // Union slots. EP line, packet and Rice process from the decoder. Regular phase 8 is driven by the coefficient scan.
 uint8_t val[20];
};
static_assert(sizeof(Side)==24);
struct Mark{uint16_t t,u,r;Side v;};
static_assert(sizeof(Mark)==30);
