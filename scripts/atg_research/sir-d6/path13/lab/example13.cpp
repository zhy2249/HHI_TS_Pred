#include <cassert>
#include "blend13.hpp"
int main(){
 using namespace blend13;
 Sample v{255,271,263,262,259,-2,0,0,0,0};
 Decoder<256,0>a;a.model.read("path13/work/atom3.dat",0);a.reset();
 Decoder<256,2>b;b.model.read("path13/work/atom13.dat",0);b.reset();
 assert(a.query(v)==257&&b.query(v)==259);
 b.commit(1);auto f=b.buf.hist[0];assert(f.score==2051&&f.mass==1024&&f.age==256);
 v.t=1;assert(b.query(v)==259&&!b.buf.hist[0].score);
 b.commit(1);b.reset();assert(!b.buf.ref[0]&&!b.buf.hist[0].mass);
 int max=0;for(auto&r:b.model.state){int count=0;for(int j=1;j<7;j++)count+=std::abs(r[j]);max=std::max(count,max);}assert(max==7814);
 for(int i=0;i<512;i++)for(int j=-12288;j<=12288;j++){
  auto t=mid(i);int64_t diff=int64_t(t)*(1024-t)*j;
  assert(rnd(diff,25)==int((diff+(1LL<<24)+(1LL<<33))/(1LL<<25))-256);
 }
}
