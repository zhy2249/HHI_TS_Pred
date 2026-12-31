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
}
