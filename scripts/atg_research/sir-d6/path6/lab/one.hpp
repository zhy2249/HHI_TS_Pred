#pragma once
#include "word.hpp"
namespace d6 {
struct Info{
 const char*id;
 int packed,lag,limit,sc,flag,keep;
};
constexpr Info stage[]={
 {"direct",0,10,32767,9,0,0},{"wide",3,10,4095,9,0,0},{"fixed",4,10,1023,9,0,0},
 {"byte",5,10,127,9,0,0},{"limited",4,9,127,9,0,0},
 {"byte2",5,10,127,9,1,0},{"mask",4,10,127,9,1,0},{"coarse",3,10,127,9,0,0},
 {"single",4,10,127,9,0,0},{"integer",4,10,127,8,0,0},
 {"small",4,10,127,10,0,0},{"mild",4,8,127,9,0,0},
 {"gamma",4,10,127,9,2,0},{"delta",4,10,127,9,3,0},
 {"soft",4,10,127,9,4,0},{"c12",4,10,2047,9,4,0},
 {"exact",0,10,32767,9,4,0},{"memory",4,10,127,9,5,0},
 {"delayed",4,10,127,9,0,1},{"alternate",4,10,127,9,0,2},
 {"force",4,10,127,9,6,0},{"pass",4,10,127,9,7,0}
};
inline int branch6(int d,int shift){return fix3::roundi(d,shift);}
inline int mapStep(int old,int q,int u,const Info&v){
 int k=std::min(q,511-q),base=v.sc-v.packed;
 int g=std::max(0,7-len(k));
 int delta=branch6(old,base+g);
 if(v.flag==1)delta=branch6(old,base+(k<96)+(k<40)+(k<16)+(k<6)+(k<2));
 if(v.flag==2)delta=branch6(old,base+std::max(0,7-len(std::min(u,511-u))));
 if(v.flag==3)delta=branch6(old,base+std::max(0,7-len(std::min(u,511-u))))+branch6(2*q-2*u,5+g);
 if(v.flag==4)delta=fix3::roundi(int64_t(old)*(2*k+1)*(1023-2*k),base+18);
 if(v.flag==6)delta=branch6(old,base);
 int lim=std::min(24,(k+3)/4);
 return q-std::clamp(delta,-lim,lim);
}
inline int raise(int s,int q,int u,const Info&v){
 int gap=q-u;int add=branch6(gap*(1<<(v.lag-v.packed))-s,v.lag);
 if(v.flag==5)add=branch6(gap,v.packed)-branch6(s,v.lag);
 if(v.flag==7)add=0;
 return std::clamp(s+add,-v.limit,v.limit);
}
template<bool Small>inline void fetch(Path<Small>&p,int k){
 p.model=k;p.strength=3;
 if(k<0){p.load("path5/work");p.model=0;return;}
 auto&net=p.net;net.mode=4;
 ifstream f(wordPath(k,Small?4:8),ios::binary);
 f.read((char*)&net.weights,sizeof net.weights);f.read((char*)net.code,sizeof net.code);f.read((char*)&p.lift,sizeof p.lift);assert(f&&f.peek()==EOF);
 p.reset();
}
}
