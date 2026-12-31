#include "arc15.hpp"
using namespace edge7;
template<bool Lite> void test(){
 Arc<Lite> a;a.prepare(".");a.reset();
 a.token=a.net.alias[1];a.stage=0;a.t=0;a.row=a.record=255;a.last.step=0;
 assert(a.token==(Lite?26720:24672)&&a.slot().write[0][0]==55);
 for(unsigned mask:{0u,65535u}){
  a.adapt.masks[0]=mask;
  int q=a.project(255,0,0);assert(q==(Lite?258:256));
 }
 Atom f{};f.id=1;f.group=0;f.r=255;
 a.net.write(a.state,f,_mm256_setzero_si256(),0,0,a.slot());
 cout<<Lite<<' '<<a.token<<' '<<a.state.h[0]<<' '<<sizeof a<<endl;
 assert(a.state.h[0]==-23);
 a.reset();assert(a.state.h[0]==0&&!a.writing&&!a.hist.ongoing);
}
int main(){setup();test<true>();test<false>();}
