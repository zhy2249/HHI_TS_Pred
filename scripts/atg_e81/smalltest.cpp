#include "../../source/Lib/CommonLib/AtgPath.h"
#include "../../source/Lib/CommonLib/AtgE4.h"
#include <iostream>
#include <stdexcept>
#include <random>
using namespace std;
int main() {
  uint64_t cases=0;
  for (unsigned v=64;v<=510;v++) {
    for(unsigned k=1;k<v;k++) {
      const unsigned r=((std::min(k,v-k)-1)*512+v-1)/v;
      if(r>255 || AtgE4::lps(v,r)!=min(k,v-k))throw runtime_error("row inverse");
      ++cases;
    }
    for (unsigned r=0;r<512;r++) {
      unsigned lp=AtgE4::lps(v,r),u=v-lp;
      unsigned x=lp<<min(6u,8u-(31u-__builtin_clz(lp))),y=u<<(u<256);
      if(min(x,y)<64 || max(x,y)>510)throw runtime_error("width closure");
    }
  }
  cout<<"width-inverse="<<cases<<" state="<<sizeof(AtgPath::State)<<" bytes view="<<sizeof(AtgPath::View)<<" mixture="<<sizeof(AtgPath::Share)<<"\n";
  mt19937 rng(811);
  AtgPath::Share m;
  for(unsigned i=0;i<200000;i++) {
    unsigned v=64+rng()%447,g=rng()%20;
    unsigned r[3]={unsigned(rng()%512),unsigned(rng()%512),unsigned(rng()%512)};
    unsigned q=m.choose(g,v,r);
    if (q>=512)throw runtime_error("invalid projection");
    auto lp=AtgE4::lps(v,q);
    unsigned k=q>=256?v-lp:lp;
    if (k!=std::clamp(unsigned((v*m.one+m.all/2)/m.all),1u,v-1))throw runtime_error("bad projection");
    m.observe(g,rng()%2);
    unsigned total=0;
    for(auto w:m.group[g].w){if(!w)throw runtime_error("zero weight"); total+=w;}
    if(total<m.W||total>m.W+2)throw runtime_error("normalization");
    if (i%199==0)m.terminationZero();
    if (i%1103==0)m.align();
  }
  cout<<"200000 updates ok\n";
}
