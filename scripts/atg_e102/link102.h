#pragma once
#include <algorithm>
#include <cstdint>
namespace e102 {
inline int floor2(int v,int n){return v>=0?v>>n:-1-((-1-v)>>n);}
inline int weight(int r){
    const int k=std::min(2*r+1,1023-2*r);
    const int j=k>>7;
    return ((7-2*j)*k+128*j*(j+1));
}
inline int one(int r,int d){
    return r+floor2(512+weight(r)*std::clamp(d,-64,64),10);
}
inline int quad(int r,int d){
    int m=2*r+1;
    return int(unsigned(m*(65536+(1024-m)*std::clamp(d,-64,64)))>>17);
}
inline int halves(int r,int d){
    d=std::clamp(d,-96,96);
    for(int i=0;i<2;i++){int m=2*r+1;r=int(unsigned(m*(131072+(1024-m)*d))>>18);}
    return r;
}
inline int sharp(int r,int d){
    return std::clamp(r+floor2(512+weight(r)*std::clamp(d,-96,96),10),0,511);
}
inline int prob(int k,int r,int d){
    if(k==0)return halves(r,d);
    if(k==1)return one(r,d);
    if(k==2)return quad(r,d);
    return sharp(r,d);
}
}
