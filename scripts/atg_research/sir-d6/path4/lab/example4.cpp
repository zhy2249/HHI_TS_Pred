#include "shared.hpp"
using namespace a4x;
int main(){
 int slots=0,candidates=0;
 for(int t=0;t<Tasks;t++){
  auto&b=Map128.rule[t];unsigned p=plan128.v[t];
  assert((b.id>=0)==bool(p));
  if(!p)continue;
  assert((p>>9)==unsigned(b.off)&&((p>>4)&7)==unsigned(b.layout)&&10+((p>>7)&3)==unsigned(b.shift));
  assert(b.off==slots);
  slots+=capacities[b.layout];candidates++;
  for(int u=0;u<64;u++)for(int v=0;v<64;v++){
   Atom a{};a.group=t;
   for(int i=0;i<F;i++)a.key[i]=(i%2?u:v);
   a.id=u+v*17;
   int k=key4(locate(a,p),b.layout);
   assert(k<capacities[b.layout]&&k==key4(value(a,b.id),b.layout));
  }
 }
 assert(slots==128&&candidates==21);
 cout<<"classes "<<candidates<<" registers "<<slots<<" plan "<<sizeof(plan128)<<" bookkeeping "<<sizeof(Aggregate)<<"\n";
 setup();Aggregate filter;Atom a{};a.kind=1;
 int ix=pack(quant(3,8),quant(1,8));a.key[10]=ix;
 filter.open(a);int j=filter.at;
 assert(ix==25&&j==116);
 filter.val[j]=3072;
 int t=filter.open(a);assert(t==2);
 int entry[]={128,192,256},y[]={1,1,0};
 cout<<"packed "<<ix<<" slot "<<j<<" tick "<<t<<"\n";
 for(int i=0;i<3;i++){
  filter.part=i;int q=code3(entry[i],t);
  filter.finish(q,y[i]);
  cout<<i<<" y "<<y[i]<<" row "<<q<<" increment "<<innovation(q,y[i])<<" sum "<<filter.sum<<" live "<<int(filter.ongoing)<<" register "<<filter.val[j]<<"\n";
  if(i<2)assert(filter.ongoing&&filter.val[j]==3072);
 }
 assert(!filter.ongoing&&filter.val[j]==3072+filter.sum-6);
 filter.reset();assert(!filter.ongoing&&filter.val[j]==0);
 // All short paths stop at their own final zero or at the seventh continuation.
 for(int minStep:{0,1})for(int end=minStep;end<=8;end++){
  filter.reset();filter.open(a);
  for(int i=minStep;i<=min(7,end);i++){
   filter.part=i;
   filter.finish(255,i!=end);
   assert(filter.ongoing==(i<min(7,end)));
  }
 }
 for(int z=-32767;z<=32767;z++)for(int d:{-2048,2048})assert(abs(push4(z,d))<=32767);
 cout<<"all sites, forced starts, escape paths and state bounds pass\n";
}
