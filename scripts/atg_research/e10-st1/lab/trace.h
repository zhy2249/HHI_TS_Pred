#pragma once
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include "schema.h"
namespace sttrace {
inline uint8_t buf[5+(st1::maxtest+7)/8];
inline FILE* file=nullptr;
inline void write(const void* p,unsigned n){
 if(!file || fwrite(p,1,n,file)!=n)std::abort();
}
inline void begin(){
 if(!file)file=fopen("events.dat","wb");
 uint8_t start=255; write(&start,1);
}
inline void end(){uint8_t end=254;write(&end,1);if(fflush(file))std::abort();}
inline void header(unsigned g,unsigned r,unsigned mask){
 buf[0]=uint8_t(g);buf[1]=uint8_t(r);buf[2]=uint8_t(r>>8);buf[3]=uint8_t(mask);buf[4]=uint8_t(mask>>8);
}
inline void regular(unsigned y){
 buf[2]|=uint8_t(y<<1);
 write(buf,5+(st1::sizes[buf[0]]+7)/8);
}
inline void ep(unsigned x,unsigned n){
 if(n>32)std::abort();
 uint8_t k=uint8_t(64+n);write(&k,1);write(&x,(n+7)/8);
}
}
