// Only the private encoder exported by j_build.py includes this file.
#pragma once
#include "TsR13SearchDiagnostic.h"
#include "CommonLib/RdCost.h"
#include <array>
#include <cinttypes>
#include <cstring>
#include <mutex>

namespace R17Shadow
{
static_assert(WCG_EXT && RDOQ_CHROMA_LAMBDA && SCALE_BITS==15);
constexpr int methods[]={TsFixedPrediction::r17Prefix, TsFixedPrediction::r17Price, TsFixedPrediction::r17Partition};

inline uint64_t word(double x)
{
  uint64_t bits;
  static_assert(sizeof(bits)==sizeof(x));
  std::memcpy(&bits,&x,sizeof(x));
  return bits;
}
inline bool valid(double j) { return j>=0 && j<MAX_DOUBLE/4; }

struct Trial
{
  uint64_t frac=0, distortion=0;
  double scale=0, cost=MAX_DOUBLE;
  unsigned cbf=0, lookups=0, swaps=0, flags=0;

  bool same(const Trial &t) const
  {
    return frac==t.frac && distortion==t.distortion && word(scale)==word(t.scale) &&
           word(cost)==word(t.cost) && cbf==t.cbf;
  }
};

struct Capture
{
  std::array<Trial,2> prices{};
  int size=0;
};
inline thread_local Capture *active=nullptr;

// Preserve each native caller's actual WCG lambda selection. The separate
// inter component may compare a second, all-zero result in this same call.
inline double measured(RdCost &rd,uint64_t frac,Distortion dist,bool unadjusted=true)
{
  const double j=rd.calcRdCost(frac,dist,unadjusted);
  if (active)
  {
    CHECK(active->size>=2,"Unexpected additional transform score");
    const double scale=rd.calcRdCost(0,1,unadjusted);
    CHECK(valid(j) && word(scale*double(dist)+double(frac))!=word(j),"Native score did not decompose");
    active->prices[active->size++]={frac,uint64_t(dist),scale,j};
  }
  return j;
}

struct Scope
{
  explicit Scope(int mode,Capture &c)
  {
    using namespace TsFixedPrediction;
    CHECK(comparisonMode || active,"Nested paired evaluation");
    comparisonMode=mode;
    active=&c;
    comparisonLookups=comparisonSwaps=comparisonFlags=0;
  }
  ~Scope()
  {
    TsFixedPrediction::comparisonMode=0;
    active=nullptr;
  }
};

inline Trial readTrial(const Capture &c,double j,const TransformUnit &tu,CompID first,CompID last)
{
  CHECK(!std::isfinite(j) || j<0 || (!valid(j) && j!=MAX_DOUBLE),"Unexpected owner sentinel");
  Trial result;
  if (valid(j))
  {
    // A zero competitor wins only on strict improvement, so in a tie the
    // last recorded (nonzero) evaluation supplies the operands.
    int i=c.size-1;
    while (i>=0 && word(c.prices[i].cost)!=word(j)) { --i; }
    CHECK(i<0,"Missing native RD operands");
    result=c.prices[i];
  }
  for (int i=first;i<=last;++i)
  {
    result.cbf|=unsigned(TU::getCbf(tu,CompID(i)))<<i;
  }
  result.lookups=TsFixedPrediction::comparisonLookups;
  result.swaps=TsFixedPrediction::comparisonSwaps;
  result.flags=TsFixedPrediction::comparisonFlags;
  return result;
}

struct Row
{
  uint64_t total=0,changed=0,paired=0,baseInvalid=0,altInvalid=0,bothInvalid=0;
  uint64_t lower=0,higher=0,baseWins=0,altWins=0,enters=0,leaves=0;
  uint64_t comparable=0,betterBest=0,worseBest=0,lookups=0,swaps=0,flags=0;
  long double j0=0,j1=0,rateDelta=0,distDelta=0,min0=0,min1=0,gain=0,harm=0;

  int add(const Trial &a,const Trial &b,double previous,bool edited)
  {
    ++total;
    changed+=edited;
    lookups+=b.lookups;
    swaps+=b.swaps;
    flags+=b.flags;
    const bool ok0=valid(a.cost), ok1=valid(b.cost);
    const bool win0=ok0 && a.cost<previous, win1=ok1 && b.cost<previous;
    baseWins+=win0;
    altWins+=win1;
    enters+=win1 && !win0;
    leaves+=win0 && !win1;
    baseInvalid+=!ok0 && ok1;
    altInvalid+=ok0 && !ok1;
    bothInvalid+=!ok0 && !ok1;
    if (ok0 && ok1)
    {
      ++paired;
      lower+=b.cost<a.cost;
      higher+=b.cost>a.cost;
      j0+=a.cost;
      j1+=b.cost;
      rateDelta+=static_cast<long double>(b.frac)-a.frac;
      distDelta+=static_cast<long double>(b.scale*double(b.distortion))-a.scale*double(a.distortion);
    }
    const double left=std::min(previous,a.cost),right=std::min(previous,b.cost);
    if (valid(left) && valid(right))
    {
      ++comparable;
      min0+=left;
      min1+=right;
      betterBest+=right<left;
      worseBest+=right>left;
      if (right<left) { gain+=left-right; }
      if (right>left) { harm+=right-left; }
    }
    if (!ok0 || !ok1) { return !ok0 && !ok1 ? 0 : (!ok0 ? 1 : 2); }
    if (right<left) { return 3; }
    if (right>left) { return 4; }
    return b.cost<a.cost ? 5 : (b.cost>a.cost ? 6 : 7);
  }
};

struct Stats
{
  Row rows[3][2][6][3]{};
  bool sampled[3][2][6][8]{};
  uint64_t calls[6]{},fingerprints[6]{};
  std::mutex lock;

  bool checkBuffers(int owner)
  {
    std::lock_guard<std::mutex> guard(lock);
    const auto n=++calls[owner];
    const bool check=n<=4 || n%4096==0;
    fingerprints[owner]+=check;
    return check;
  }

  void add(const TransformUnit &tu,CompID c,int owner,int method,const Trial &base,
           const Trial &test,double previous,bool changed)
  {
    std::lock_guard<std::mutex> guard(lock);
    const int isI=int(tu.cs->slice->isIntra());
    auto &r=rows[method][isI][owner][int(c)];
    const int bucket=r.add(base,test,previous,changed);
    // At most 288 witness pairs per process, independent of frame count.
    if (sampled[method][isI][owner][bucket]) { return; }
    sampled[method][isI][owner][bucket]=true;
    const auto &a=tu.blocks[c];
    std::printf("@R17JW %d %d %d %d %d %d %d %d %u %u %d %d %" PRIu64,
      method,isI,owner,int(c),tu.cs->slice->m_poc,tu.cu->qp,a.x,a.y,a.width,a.height,
      int(changed),bucket,word(previous));
    for (const auto &t : {base,test})
    {
      std::printf(" %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %u %u",
                  t.frac,t.distortion,word(t.scale),word(t.cost),unsigned(!valid(t.cost)),t.cbf);
    }
    std::printf(" %d %d %d\n",int(test.cost<base.cost)-int(test.cost>base.cost),
                int(test.cost<base.cost && test.cost<previous),int(base.cost<test.cost && base.cost<previous));
  }

  ~Stats()
  {
    for (int owner=0;owner<6;++owner)
    {
      std::printf("@R17JV %d %" PRIu64 " %" PRIu64 "\n",owner,calls[owner],fingerprints[owner]);
      for (int mode=0;mode<3;++mode) for (int isI=0;isI<2;++isI) for (int comp=0;comp<3;++comp)
      {
        const auto &r=rows[mode][isI][owner][comp];
        if (!r.total) { continue; }
        std::printf("@R17JS %d %d %d %d",mode,isI,owner,comp);
        for (uint64_t n : {r.total,r.changed,r.paired,r.baseInvalid,r.altInvalid,r.bothInvalid,r.lower,r.higher,
                           r.baseWins,r.altWins,r.enters,r.leaves,r.comparable,r.betterBest,r.worseBest,r.lookups,r.swaps,r.flags})
          std::printf(" %" PRIu64,n);
        for (long double v : {r.j0,r.j1,r.rateDelta,r.distDelta,r.min0,r.min1,r.gain,r.harm})
          std::printf(" %.20Lg",v);
        std::printf("\n");
      }
    }
  }
};
inline Stats &stats() { static Stats s; return s; }

inline uint64_t fingerprint(TransformUnit &tu,CompID first,CompID last,CABACWriter &estimator)
{
  using namespace R13SearchDiagnostic;
  uint64_t h=contextHash(estimator.getCtx());
  for (int i=first;i<=last;++i)
  {
    const auto &area=tu.blocks[CompID(i)];
    h=hashValue(h,bufferHash(tu.cs->getRecoBuf(area)));
    h=hashValue(h,bufferHash(tu.cs->getResiBuf(area)));
    h=hashValue(h,bufferHash(tu.cs->getPredBuf(area)));
    h=hashValue(h,bufferHash(tu.cs->getOrgResiBuf(area)));
    h=hashValue(h,bufferHash(tu.cs->picture->getRecoBuf(area)));
  }
  return h;
}

template<class Evaluate>
void observe(TransformUnit &tu,CompID comp,bool joint,MtsType tr,CABACWriter &estimator,
             int owner,double previous,const Evaluate &evaluate)
{
  using namespace TsFixedPrediction;
  if (tr!=MtsType::SKIP || tu.noResidual || tu.cu->getBdpcmMode(comp)!=BdpcmMode::NONE ||
      tu.cs->slice->m_tsResidualCodingDisabledFlag)
  {
    evaluate();
    return;
  }
  CHECK(mode()!=1 || active || previous<0 || !std::isfinite(previous),"Not a Current entrance");
  const CompID first=joint ? COMP_Cb : comp, last=joint ? COMP_Cr : comp;
  R8SearchEntry entry(tu,first,last);
  const Ctx initial(estimator.getCtx());
  const auto baseLevel=estimator.getCtx().getBaseLevel();
  auto &est=estimator.pairedEstimator();
  const auto counters=est.pairedState();
  const auto run=[&](int role) {
    Capture capture;
    Scope scope(role,capture);
    const double j=evaluate();
    return readTrial(capture,j,tu,first,last);
  };
  const auto restore=[&]() {
    entry.restore(tu);
    estimator.getCtx()=initial;
    estimator.getCtx().setBaseLevel(baseLevel);
    est.restorePairedState(counters);
  };
  const Trial parent=run(1);
  const auto parentCounters=est.pairedState();
  std::vector<TCoeff> original;
  for (int i=first;i<=last;++i)
  {
    const auto q=tu.getCoeffs(CompID(i));
    CHECK(q.stride!=int(q.width),"Expected contiguous TU coefficient storage");
    original.insert(original.end(),q.buf,q.buf+q.area());
  }
  const auto sameQ=[&]() {
    size_t offset=0;
    for (int i=first;i<=last;++i)
    {
      const auto q=tu.getCoeffs(CompID(i));
      if (!std::equal(q.buf,q.buf+q.area(),original.begin()+offset)) { return false; }
      offset+=q.area();
    }
    return true;
  };
  const bool check=stats().checkBuffers(owner);
  const uint64_t expected=check ? fingerprint(tu,first,last,estimator) : 0;
  for (int i=0;i<3;++i)
  {
    restore();
    const Trial trial=run(methods[i]);
    stats().add(tu,comp,owner,i,parent,trial,previous,!sameQ());
  }
  // Commit only Current, including all its native scratch and filter outputs.
  restore();
  const Trial final=run(1);
  CHECK(mode()!=1 || !parent.same(final) || !sameQ() || est.pairedState()!=parentCounters,
        "Current coefficient, CBF, estimate or score mismatch on replay");
  CHECK(check && expected!=fingerprint(tu,first,last,estimator),"Current context or pixel replay mismatch");
}
}
