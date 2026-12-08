// Native observer for the preregistered separate inter-component owner.
#pragma once
#include "cf2_owner_phase.h"
#include <cinttypes>
#include <cstring>

namespace R16OwnerProbe
{
inline uint64_t bits(double d)
{
  uint64_t u;
  static_assert(sizeof(u) == sizeof(d));
  std::memcpy(&u, &d, sizeof(u));
  return u;
}

struct Result
{
  uint64_t frac, distortion;
  double scale, cost;
  bool invalid, cbf;
  TCoeff absSum;
  bool same(const Result &b) const
  {
    return frac == b.frac && distortion == b.distortion && bits(scale) == bits(b.scale) &&
           bits(cost) == bits(b.cost) && invalid == b.invalid && cbf == b.cbf && absSum == b.absSum;
  }
};

struct Counts
{
  std::mutex mutex;
  using Key = std::tuple<int,bool,bool,bool,bool,bool,int,bool>;
  std::array<uint64_t,MAX_NUM_TBLOCKS> eligible{}, paired{}, checkedBuffers{};
  std::map<Key,uint64_t> totals;

  bool entered(CompID comp, bool certified)
  {
    std::lock_guard<std::mutex> lock(mutex);
    ++eligible[comp];
    if (!certified) { return false; }
    return ++paired[comp] <= 32;
  }

  void add(const TransformUnit &tu, CompID comp, unsigned baselineHits, unsigned altHits,
           bool changed, bool checked, const Result &a, const Result &b, double previous)
  {
    std::lock_guard<std::mutex> lock(mutex);
    const int direction = (b.cost > a.cost) - (b.cost < a.cost);
    const bool newBest = b.cost < previous && b.cost < a.cost;
    const Key key{int(comp),changed,a.invalid,b.invalid,a.cbf,b.cbf,direction,newBest};
    if (checked) { ++checkedBuffers[comp]; }
    if (++totals[key] > 16) { return; }
    const auto &area=tu.blocks[comp];
    std::printf("@R16OWNER %d %d %d %d %u %u %d %d %u %u %d",
                int(comp),tu.cs->slice->m_poc,area.x,area.y,area.width,area.height,tu.cu->qp,
                int(changed),baselineHits,altHits,int(checked));
    for (const auto &r : {a,b})
    {
      std::printf(" %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %d %d %d",
                  r.frac,r.distortion,bits(r.scale),bits(r.cost),int(r.invalid),int(r.cbf),int(r.absSum));
    }
    std::printf(" %" PRIu64 " %d %d\n",bits(previous),direction,int(newBest));
  }

  ~Counts()
  {
    for (size_t c=0;c<eligible.size();++c)
      if (eligible[c])
        std::printf("@R16OWNERCOVER %zu %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
                    c,eligible[c],paired[c],checkedBuffers[c]);
    for (const auto &kv : totals)
    {
      const auto &[c,changed,invalid0,invalid1,cbf0,cbf1,direction,newBest]=kv.first;
      std::printf("@R16OWNERCOUNT %d %d %d %d %d %d %d %d %" PRIu64 "\n",
                  c,int(changed),int(invalid0),int(invalid1),int(cbf0),int(cbf1),direction,int(newBest),kv.second);
    }
  }
};

inline Counts &counts() { static Counts c; return c; }

// Five saved pixel areas and the public CABAC probability/adaptation fields.
inline std::array<uint64_t,6> outputFingerprint(const TransformUnit &tu, CompID c, CABACWriter &estimator)
{
  const auto &a=tu.blocks[c];
  using namespace R13SearchDiagnostic;
  return {bufferHash(tu.cs->getRecoBuf(a)),bufferHash(tu.cs->getResiBuf(a)),bufferHash(tu.cs->getPredBuf(a)),
          bufferHash(tu.cs->getOrgResiBuf(a)),bufferHash(tu.cs->picture->getRecoBuf(a)),contextHash(estimator.getCtx())};
}

template<class Evaluate, class Read>
void observe(TransformUnit &tu, CompID comp, MtsType tr, CABACWriter &estimator, double previous,
             const Evaluate &evaluate, const Read &read)
{
  using namespace TsFixedPrediction;
  if (r8PublicMode(mode()) != 17 || tr != MtsType::SKIP || tu.jointCbCr || tu.noResidual ||
      tu.cu->predMode != MODE_INTER || tu.cu->getBdpcmMode(comp) != BdpcmMode::NONE ||
      tu.cs->slice->m_tsResidualCodingDisabledFlag)
  {
    r8OwnerSearch(tu,comp,false,tr,estimator,4,evaluate);
    return;
  }
  CHECK(phase != Phase::outside,"Nested R16 owner trace");
  R8SearchEntry entry(tu,comp,comp);
  const Ctx initial(estimator.getCtx());
  const auto trial = [&](Phase next) {
    phase=next;
    hits=0;
    const double j=evaluate();
    phase=Phase::outside;
    const auto r=read();
    CHECK(bits(j)!=bits(r.cost) || !std::isfinite(j) || j<0, "Unexpected R16 inter owner cost");
    return r;
  };
  const Result a=trial(Phase::parent);
  const unsigned baselineHits=hits;
  const bool checked=counts().entered(comp,baselineHits!=0);
  if (!baselineHits) { return; }

  const auto q=tu.getCoeffs(comp);
  CHECK(q.stride!=int(q.width),"Unexpected strided R16 TU coefficients");
  const std::vector<TCoeff> parent(q.buf,q.buf+q.area());
  const auto sameQ = [&]() {
    const auto v=tu.getCoeffs(comp);
    return std::equal(parent.begin(),parent.end(),v.buf);
  };
  std::array<uint64_t,6> original{};
  if (checked) { original=outputFingerprint(tu,comp,estimator); }
  entry.restore(tu);
  estimator.getCtx()=initial;
  const Result b=trial(Phase::corrected);
  const unsigned altHits=hits;
  const bool changed=!sameQ();
  entry.restore(tu);
  estimator.getCtx()=initial;
  const Result repeat=trial(Phase::replay);
  CHECK(!a.same(repeat) || hits!=baselineHits || !sameQ(),"R16 parent result changed during replay");
  CHECK(checked && original!=outputFingerprint(tu,comp,estimator),"R16 parent buffers/context changed");
  counts().add(tu,comp,baselineHits,altHits,changed,checked,a,b,previous);
}
}
