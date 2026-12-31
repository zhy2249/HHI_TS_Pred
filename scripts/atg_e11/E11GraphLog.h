#pragma once
#include "E11Graph.h"
#include <cstdlib>
#include <cstdio>
namespace orbit {
inline unsigned step=0,poc=0;
inline void log(const CodingUnit *l,const CodingUnit*a,const Partitioner&part){
 static FILE*f=std::fopen(std::getenv("E11_GRAPH"),"wb");
 Geo z;observe(z,l,a,part);
 unsigned head[2]={poc,step};
 if(!f||std::fwrite(head,sizeof(head),1,f)!=1||std::fwrite(z.data(),z.size(),1,f)!=1)std::abort();
}
}
