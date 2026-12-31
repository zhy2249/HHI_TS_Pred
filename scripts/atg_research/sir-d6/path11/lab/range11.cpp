#include "shared11.hpp"
#include <cassert>
#include <iostream>
int main(){
 long long n=0,far=0;int tiny=0,extreme=0;
 for(int j=0;j<=512;j++){
  int last=-2;
  for(int d=-4096;d<=4096;d++){
   int out=forecast11::project11(j,d);
   int prob=out==512?512:2*out+1;int raw=j==512?512:2*j+1;
   assert(prob>=last&&prob>=1&&prob<=1023);
   if(d==0)assert(j==out);
   if(j<512)assert(out<512);
   if(d<0)assert(prob<=raw);
   if(d>0)assert(prob>=raw);
   int inv=forecast11::project11(j==512?512:511-j,-d);
   int diff=prob+(inv==512?512:2*inv+1)-1024;
   assert(diff==0||diff==2);
   far+=diff!=0;tiny+=prob==raw;last=prob;n++;
   extreme=std::max(extreme,abs(raw-prob));
  }
 }
 std::cout<<n<<" "<<far<<" "<<tiny<<" "<<extreme<<"\n";
}
