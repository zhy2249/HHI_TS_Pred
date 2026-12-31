#include "../prototype/TQ17.h"
#include <cstdint>
#include <algorithm>
extern "C" std::uint64_t cross(unsigned n,const unsigned* off,const std::uint16_t* pos,const std::uint16_t* a,const unsigned char* intra,unsigned char*out){
 std::uint64_t sum=0;
 for(unsigned j=0;j<n;j++){
   tq17::Summary t{};
   for(unsigned l=off[j];l<off[j+1];l++)t.add(pos[l],a[l]);
   unsigned v=t.s+4*t.h+16*t.answer(intra[j])+64*unsigned(t.active(intra[j]));
   out[j]=v;sum+=v;
 }
 return sum;
}
