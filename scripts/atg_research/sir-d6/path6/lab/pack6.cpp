#include "one.hpp"
#include "trim.hpp"
using namespace d6;
int main(){
 Path<false> a;fetch(a,3);
 Reduced b;auto&u=a.net.weights;
 memcpy(b.exp,u.exp,sizeof b.exp);memcpy(b.code,a.net.code,sizeof b.code);
 memcpy(b.terms,u.terms,baseWrite*16);b.lift=a.lift;
 int h=0,omitted=0;
 for(int k=0;k<Events;k++)for(int y=0;y<2;y++){
  if(y&&discard(k)){omitted++;continue;}
  int idx=code6(k,y);assert(idx==h++);
  memcpy(b.alpha+8*idx,u.alpha+8*(2*k+y),8);
  memcpy(b.terms+16*(baseWrite+idx),u.terms+16*(baseWrite+2*k+y),16);
 }
 assert(h==Keep&&omitted==Drop);p5::save5("path6/work/Fold16.bin",&b,sizeof b);
 cout<<h<<' '<<omitted<<' '<<sizeof(b)<<' '<<sizeof(Forecast<true>)<<' '<<sizeof(Forecast<false>)<<'\n';
}
