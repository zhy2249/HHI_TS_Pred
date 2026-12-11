#include "CommonLib/TsSignMarginFast.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>

int main(int argc,char **argv)
{
  if(argc!=2)return 2;
  FILE *out=std::fopen(argv[1],"w");if(!out)return 2;
  unsigned count=0,slots=0;
  for(int h=-255;h<=255;++h){
    unsigned slot=TsSignMarginFast::slots[h+255];if(!slot)continue;++slots;
    for(unsigned j=0;j<512;++j){
      unsigned p=2*j+1,n=p*(256+h),den=n+(1024-p)*(256-h);
      unsigned scalar=std::clamp(unsigned((uint64_t(32768)*n+den/2)/den),1u,32767u);
      auto actual=TsSignMarginFast::states[slot][j];if(actual!=scalar)return 3;
      unsigned raw=64*j+32,q=(actual>>6)==j?raw:unsigned(actual);
      std::fprintf(out,"%d %u %u\n",h,raw,q);++count;
    }
  }
  unsigned cells=0;
  for(unsigned f=0;f<8;++f)for(unsigned rem=0;rem<3;++rem){
    const auto &s=TsSignMarginFast::shapes[f][rem];const auto &t=TsSignMargin::offsets[f][rem];
    for(unsigned g=0;g<16;++g){
      unsigned use=s.uniform?0:!s.pair[g%4]?g%4:g;if(t[g]!=t[use])return 4;++cells;
    }
  }
  std::fclose(out);
  std::printf("distinct_odds=%u native_rows=%u equivalent_feature_cells=%u\n",slots,count,cells);
}
