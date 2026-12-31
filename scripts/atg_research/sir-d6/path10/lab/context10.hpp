#pragma once
#include <cstdint>
namespace context10 {
struct Snap{
 uint32_t at=0;
 uint8_t step=0, pred=0,sub=0,idx=0;
 uint8_t detail=0,aux=0,extra=0,mask=0;
 uint8_t dh=0,dv=0,aff=0,chroma=0;
 uint8_t qp=0,sbt=0,joint=0,dq=0;
 uint16_t end[3]{};
 uint8_t nst[3]{},plane=0,skip=0,layer=0;
};
static_assert(sizeof(Snap)==32);
inline Snap now{};
inline bool dirty=true;
inline void blank(){now=Snap{};dirty=true;}
inline int lg(unsigned x){return x?32-__builtin_clz(x):0;}
}

