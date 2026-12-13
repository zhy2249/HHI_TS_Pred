// Compare the production group state to the R108 oracle on native scans.
// The block is translated by 16 to give the edge slots room. Missing
// neighbours are represented by zero, which makes the same comparisons.
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#define JVET_BJUT_TS_R82 1
#define JVET_BJUT_TS_R85 1
#define JVET_BJUT_TS_R86 1
#define CHECK(c,msg) do { if(c){std::fprintf(stderr,"%s\n",msg);std::abort();} } while(false)
#include "TsRankBounds.h"

struct View {
  unsigned lw,slot;
  unsigned log2CGWidth() const {return lw;}
  unsigned log2CGHeight() const {return 4-lw;}
  unsigned posX(int) const {return 16+(slot% (1u<<lw));}
  unsigned posY(int) const {return 16+(slot>>lw);}
  unsigned blockPos(int i) const {return width()*posY(i)+posX(i);}
  unsigned width() const {return 32;}
};

int main()
{
  unsigned count=0,events=0,eligible=0;
  for (unsigned j=0;j<512;++j)
  {
    for (unsigned c=0;c<2;++c)
    {
      const uint64_t m=c?156624:100347,n=c?88198:129245;
      const uint64_t num=m*(2*j+1),den=num+n*(1023-2*j);
      const uint64_t q=TsRankBounds::rows[c][j];
      assert(q<512 && q*den<=512*num && 512*num<(q+1)*den);
    }
  }
  TsRankBounds::Group write,read;
  int i,slot,l,t,left,top,x,r,prior,b,par,next,j,q,lw,bits;
  long long delta;
  int w[1024]={},d[1024]={};
  int got=0;
  while ((got=std::scanf("%d%d%d%d%d%d%d%d%d%d%d%d%d%d%d%d%lld",
    &i,&slot,&l,&t,&left,&top,&x,&r,&prior,&b,&par,&next,&j,&q,&lw,&bits,&delta))==17)
  {
    if(i==0){write={};read={};}
    assert(i>=0 && i<16 && lw>=0 && lw<=4 && slot>=0 && slot<16 && j>=0 && j<512);
    ++count;
    if (!x) continue;
    ++events;
    const View c{unsigned(lw),unsigned(slot)};
    const unsigned pos=c.blockPos(i);
    w[pos-1]=-left;w[pos-32]=top;
    // Interior rank magnitudes can differ arbitrarily as long as the
    // nonzero bit agrees. The sign choice need not agree for this rule.
    d[pos-1]=l>=0 ? (left?3:0) : left;
    d[pos-32]=t>=0 ? (top?-1:0) : -top;
    const unsigned g=write.select(c,w,i);
    assert(g==read.select(c,d,i) && write.slot==unsigned(slot) && read.slot==unsigned(slot));
    assert(write.prior==unsigned(prior) && read.prior==unsigned(prior));
    assert(q==(g?int(TsRankBounds::rows[g-1][j]):j));
    write.store(b,par);read.store(b,par);
    assert(write.states[slot]==next && read.states[slot]==next);
    eligible+=g!=0;
  }
  assert(got==EOF && count && events);
  std::printf("positions=%u gt1=%u changed=%u rows=1024\n",count,events,eligible);
}
