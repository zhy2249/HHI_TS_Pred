#include "sum16.hpp"
#include <cassert>
#include <iostream>
int main(){
 setup();int tests=0;
 for(int u=0;u<512;u++){
  int last=-1;
  for(int k=-96;k<=96;k++){
   auto v=fold16::ArcCore<true>::mergeRow(u,k);
   assert(v>=last&&v<=511);last=v;
   if(std::abs(k)<=48)assert(v==code3(u,k));
   int d=k< -48?-48:k>48?48:0;auto&a=e10::oddsRatio[k+48-d];
   uint64_t x=(2*u+1)*a.num*(d>0?8:1),y=(1023-2*u)*a.den*(d<0?8:1);
   assert(v*(x+y)<=512*x&&(v+1)*(x+y)>512*x);
   tests++;
  }
 }
 for(int z=-1572864;z<=1572864;z++){
  int k=(z+8192)>>14,r=z-k*16384;
  assert(-96<=k&&k<=96&&r>=-8192&&r<=8191&&k*16384+r==z);
 }
 int q=fold16::ArcCore<true>::mergeRow(255,3);int v=forecast11::project11(q,32);
 assert(q==272&&v==273&&code3(255,2)==266&&code3(266,1)==272);
 std::cout<<tests<<" rows, 3145729 residuals. Example "<<q<<' '<<v<<" range "<<1+((510*(511-v))>>9)<<"\n";
}
