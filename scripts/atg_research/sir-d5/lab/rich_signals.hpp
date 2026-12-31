#include "bypass.hpp"
struct Token{uint16_t c,u,r,w;U y,role,phase,plane,lw,lh,depth,mode,skip,merge,prior,earlier,run,ones,last,word,tail,prefix,already,history,index1,seq;};
static_assert(sizeof(Token)==30);
struct Rich{U geo,sp,fr,occupied,shape,quality,split,legal,route,loc,recency,vol;};
struct Token2:Token{Rich rich;};
static_assert(sizeof(Token2)==42);
