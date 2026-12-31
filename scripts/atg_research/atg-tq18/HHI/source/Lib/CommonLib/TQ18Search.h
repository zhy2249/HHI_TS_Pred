#pragma once
#include "TQ18.h"
#include <cstring>
namespace tq18 {
constexpr int area = 32 * 32;
struct Word {
  TCoeff q[area];
  int last;
  TCoeff sum;
  int64_t score;
  void install(TransformUnit& tu, TCoeff& total) const {
    std::memcpy(tu.getCoeffs(COMP_Y).buf, q, tu.Y().area()*sizeof(TCoeff));
    tu.lastPos[COMP_Y] = last;
    total = sum;
    TU::setCbfAtDepth(tu, COMP_Y, tu.depth, last>=0);
  }
};
struct Paths {
  Word words[2];
  int count = 0;
  void clear() { count = 0; }
  void add(const Word& w, int n) {
    const int at = count && words[0].score <= w.score ? 1 : 0;
    if (at == 1 && count == 2 && words[1].score <= w.score) return;
    auto copy = [n](Word& x, const Word& y){
      x.last=y.last; x.sum=y.sum; x.score=y.score;
      std::memcpy(x.q, y.q, n*sizeof(TCoeff));
    };
    if (!at && count) copy(words[1],words[0]);
    copy(words[at],w);
    count = std::min(count+1,2);
  }
};
template<class Trial> inline void refine(const Paths& p,double base,const Trial& run) {
  // The actual prediction, CABAC updates, sign prediction, reconstruction and distortion
  // are all evaluated by the calling mode search. Replay only to restore the winner.
  const double other=run(p.words[1]);
  if (!(other < base)) {
    const double result=run(p.words[0]);
    CHECK(result!=base, "TQ18: inconsistent CABAC or reconstruction on repeated mode trial");
  }
}
} // namespace tq18
