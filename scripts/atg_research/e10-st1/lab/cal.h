#pragma once
namespace st1 {
inline int floor2(int v,int n){return v>=0?v>>n:-1-((-1-v)>>n);}
// Linear interpolation of the Fisher velocity and its directional curvature.
// Both multipliers depend on the same input; the second never consumes the first.
inline int parallel(int r,int d){
    int k=std::min(2*r+1,1023-2*r);
    int a=std::max(0,k-128),b=std::max(0,k-256),c=std::max(0,k-384);
    int v=7*k-2*(a+b+c);
    int t=21*k-18*a-12*b-6*c;
    int h=std::clamp(d,-96,96);
    int x=h<0?-h:h;
    int bend=std::max(x-16,0)+std::max(x-48,0);
    int delta=(8*v)*h+(r<256?t:-t)*bend;
    return r+floor2(delta+4096-(h>0),13);
}
struct Moment{
 int16_t b=0,w=0,sum=0,dot=0;
 uint8_t n=0;
 inline int restore(int d) const{
    return d+floor2(32*int(b)+int(w)*std::clamp(d,-24,24)+512,10);
 }
 inline void observe(int z,int q,int y){
    if(n==15){
        b+=floor2(sum-int(b)+128,8);w+=floor2(dot-int(w)+128,8);
        sum=dot=0;n=0;
    }else{
        int e=1024*y-2*q-1;
        sum+=e;dot+=floor2(z*e,4);++n;
    }
 }
};
static_assert(sizeof(Moment)==10);
}
