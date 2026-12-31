#include "one.hpp"
#include "trim.hpp"
using namespace d6;
int main(){
 int s=0;int h=0;
 for(int t=0;t<16;t++){
  int q=240,u=200;
  int out=mapStep(s,q,u,stage[0]);int next=raise(s,out,u,stage[0]);
  cout<<t+1<<' '<<s<<' '<<u<<' '<<q<<' '<<out<<' '<<next<<'\n';
  s=next;
 }
 for(int id=0;id<Events;id++)for(int y=0;y<2;y++)if(!discard(id)||!y)assert(code6(id,y)==h++);
 assert(h==Keep);
 // Quantized contraction, bounds, sign reflection, and one-step drift response.
 for(int q=0;q<512;q++){
  int prev=512;
  for(int x=-32767;x<=32767;x++){
   int z=mapStep(x,q,0,stage[0]);
   assert(0<=z&&z<=511&&z<=prev&&z>=prev-1+(x==-32767? -512:0));
   assert(mapStep(-x,511-q,511,stage[0])==511-z);
   prev=z;
  }
 }
 cout<<"sizes "<<sizeof(node5::Node<false,2>)<<' '<<sizeof(Forecast<false>)<<' '<<sizeof(Forecast<true>)<<' '<<sizeof(Reduced)<<' '<<Keep<<'\n';
}
