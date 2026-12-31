#pragma once
#include "snapshot.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
namespace sttrace {
inline FILE* fp=nullptr;
inline st2::Snapshot last{};
inline void send(const void* p,unsigned n){if(!fp||std::fwrite(p,1,n,fp)!=n)std::abort();}
inline void op(uint8_t c){send(&c,1);}
inline void begin(){if(!fp)fp=std::fopen("events.dat","wb");op(255);last={};}
inline void end(){op(254);if(fflush(fp))std::abort();}
inline void ep(unsigned x,unsigned n){if(n>32)std::abort();op(uint8_t(64+n));send(&x,(n+7)/8);}
template<class S>inline void regular(unsigned y,unsigned c,unsigned raw,const S&s){
 st2::Snapshot b;st2::snapshot(b,s,15);
 if(std::memcmp(b.sp,last.sp,sizeof b.sp)) {op(1);send(b.sp,sizeof b.sp);}
 if(std::memcmp(b.path,last.path,sizeof b.path)){op(2);send(b.path,sizeof b.path);}
 if(std::memcmp(b.fr,last.fr,sizeof b.fr)){op(3);send(b.fr,sizeof b.fr);}
 last=b;
 if(raw>511||c>=1362||y>1)std::abort();
 uint16_t r[2]={uint16_t(c+2048*y),uint16_t(raw)};
 op(0);send(r,sizeof r);
}
}
