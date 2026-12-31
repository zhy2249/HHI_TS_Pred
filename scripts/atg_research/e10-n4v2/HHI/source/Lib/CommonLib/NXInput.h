#pragma once
#include <cstdint>
struct CodingUnit;
namespace nx {
constexpr int D=162;
struct Input {
 uint8_t x[D]{};
 unsigned mode=0,mask=0,kind=0;
 unsigned pos=0,prefix=0,previous=0,steps=0,flags=0;
 unsigned w=0,h=0,mx=0,my=0;
 const CodingUnit *left=nullptr, *above=nullptr;
 bool prepared=false;
};
unsigned predict(Input&,unsigned,unsigned,unsigned,unsigned);
void finish(Input&,unsigned,unsigned,unsigned);
}
