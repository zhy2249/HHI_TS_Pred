#include "DepQuant.cpp"
#include <iostream>
#include <vector>
#include <cstdlib>
#define REQUIRE_OK(x) do { if (!(x)) { std::cerr << #x << " at " << __LINE__ << '\n'; std::exit(3); } } while(0)
int main() {
  unsigned seqs=0,tags=0,tested=0,offered=0,swaps=0;
  for(unsigned n=1;n<=18;n++)for(unsigned e=0;e<(1u<<n);e++){
    tq18::Summary a;
    unsigned ref=0,h=0;
    for(unsigned j=n;j-->0;){
      const unsigned p=(e>>j)&1;
      ref=(g_stateTransTab[1] >> (8*ref+4*p))&15;
      if(p)h^=1+j%3;
    }
    for(unsigned j=0;j<n;j++)a.add(j,2+((e>>j)&1));
    REQUIRE_OK(a.s==ref && a.h==h);
    ++seqs;
  }
  for(unsigned K=0;K<=40;K++)for(unsigned U=K;U<=64;U++){
    if(!K && U)continue;
    for(unsigned s=0;s<4;s++)for(unsigned h=0;h<4;h++)for(bool intra:{true,false}){
      ++tags;
      tq18::Summary a{K,U,s,h};
      const bool on=K>=(intra?16u:7u);
      const unsigned cnt=intra?MTS_NCANDS[(U>MTS_TH_COEFF[0])+(U>MTS_TH_COEFF[1])]:4;
      const unsigned core=intra?s^h:((h&1)*2+(h>>1));
      REQUIRE_OK(a.count(intra)==cnt && a.active(intra)==on && a.answer(intra)==core);
      unsigned ok=0;
      for(unsigned t=0;t<=6;t++){
        auto p=tq18::plan(a,intra,t); ++tested;
        const bool possible=t<cnt && (!on || core==(t<=3?t:t-2));
        REQUIRE_OK((p.length>=0)==possible);
        if(!possible)continue;
        ++ok; ++offered;
        int normal=cnt==1?0:cnt==6&&t>=2?3:2;
        REQUIRE_OK(p.length==normal-(on?2:0));
        REQUIRE_OK(p.value<(1u<<p.length));
        unsigned got=on?core+(p.length?p.value*2:0):(p.length==3?p.value-2:p.value);
        REQUIRE_OK(got==t);
        bool r=JVET_BJUT_TQ18==2 && on && ((intra && ((t==0&&s==1)||(t==5&&s==2)))||(!intra&&t==3&&s==1));
        REQUIRE_OK(tq18::replacement(a,intra,t)==r);
        swaps+=r;
      }
      REQUIRE_OK(ok==(on?1u+(cnt==6&&core>=2):cnt));
    }
  }
  std::cout << TQ18_NAME << "," << seqs << "," << tags << "," << tested << "," << offered << "," << swaps << ","
    << sizeof(DQIntern::TqBank) << "," << sizeof(DQIntern::TqEdge) << "," << sizeof(DQIntern::TqColumn) << ","
    << sizeof(DQIntern::TqBank::Prefix) << "," << sizeof(tq18::Paths) << "," << sizeof(tq18::Summary) << ",";
#if JVET_BJUT_TQ18==2
  std::cout << sizeof(tq16::weights);
#else
  std::cout << 0;
#endif
  std::cout << "\n";
}
