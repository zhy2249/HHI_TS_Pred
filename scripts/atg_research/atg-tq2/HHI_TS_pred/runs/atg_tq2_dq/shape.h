#pragma once
#include <array>
#include <vector>
#include <algorithm>
#include <cmath>
#include <stdexcept>
#include <cstdint>
namespace dq {
using Costs=std::array<int,4>;
constexpr int INF=1000;
inline int tr(int s,int q){return ((s&1)<<1)^((s>>1)^(std::abs(q)&1));}
inline int rec(int s,int q){return 2*q-((q>0)-(q<0))*(s&1);}
inline int diff(int s,int parity,int k){
 int x=std::abs(k),m=(x+(s&1))/2;
 int lo=std::max(parity,m-((m^parity)&1)),hi=lo+2;
 int a=x-rec(s,lo),b=x-rec(s,hi);return std::min(a*a,b*b);
}
inline Costs advance(const Costs &a,int k,bool rev){
 Costs b={INF,INF,INF,INF};
 for(int s=0;s<4;++s)for(int p=0;p<2;++p){
   int t=tr(s,p);int i=rev?t:s,j=rev?s:t;
   b[j]=std::min(b[j],a[i]+diff(s,p,k));
 }
 return b;
}
inline int extra(int v,const Costs&left,const Costs&right){
 int best=INF;
 for(int s=0;s<4;s++){
   if(v&&((s^std::abs(v))&1))continue;
   int q=v?(std::abs(v)+(s&1))/2:0;
   best=std::min(best,left[s]+right[tr(s,q)]);
 }
 return best;
}
struct Width{
 int lhs=24,rhs=24,L[4],R[4];
};
inline Width cell(int k,const Costs&l,const Costs&r){
 Width w{};
 for(int d=1;d<=4;d++){
   int a=extra(k-d,l,r),b=extra(k+d,l,r);
   w.L[d-1]=a;w.R[d-1]=b;
   w.lhs=std::min(w.lhs,6*(d*d+a)/d);w.rhs=std::min(w.rhs,6*(d*d+b)/d);
 }
 return w;
}
}
