#pragma once
#include "CABACWriter.h"
#include "CommonLib/Picture.h"
#include "CommonLib/Reshape.h"
#include "CommonLib/TrQuant.h"
#include "CommonLib/TsTerminalRefine.h"
#if JVET_BJUT_TS_R56
#include "CommonLib/TsSignMarginFast.h"
#include "CommonLib/ContextModelling.h"
#endif
#include <cmath>
#include <limits>

namespace TsTerminalRefine
{
struct Scored
{
  uint64_t rate=0;
  int64_t distortion=0;
#if JVET_BJUT_TS_R58
  int64_t filteredDistortion=0,moment=0,sourceNoise=0;
#endif
  bool hasSigns=false;
  std::vector<Pel> residual;
};
struct Evaluator
{
  BitEstimator_Std estimator;
  CABACWriter writer;
  Scored first,second;
  std::vector<uint8_t> flags;
  const Scored *selected=nullptr;
  uint64_t scored=0,won=0;
  std::array<unsigned,8> sampled{};
  Evaluator():writer(estimator,nullptr){}
  static bool trace()
  {
    static const bool on=[](){const char *v=std::getenv("TS_R54_STATS");return v && v[0]=='1' && !v[1];}();return on;
  }
  ~Evaluator(){if(trace())std::fprintf(stderr,"R54_TOTAL %llu %llu\n",(unsigned long long)scored,(unsigned long long)won);}

  static bool lower(int64_t deltaRate,int64_t deltaSse,double lambda)
  {
    // Compare the exact native double lambda as an integer ratio. C/E 10-bit
    // rates and SSE changes fit the wide products, including their sign.
    int exponent=0;const double mantissa=std::frexp(lambda,&exponent);
    if(!std::isfinite(lambda) || lambda<=0)return false;
#if defined(__SIZEOF_INT128__)
    if(exponent>=-6 && exponent<=53)
    {
      const int64_t significand=static_cast<int64_t>(std::ldexp(mantissa,53));
      using Wide=__int128_t;
      const Wide denominator=Wide(1)<<(53-exponent);
      return Wide(deltaRate)*significand+Wide(deltaSse)*32768*denominator<0;
    }
#else
    (void)mantissa;
#endif
    // These integer differences are exact in binary64 for supported TU sizes.
    // In cancellation with a nonzero SSE, the exact result cannot be subnormal.
    // fma rounds only once. A zero SSE is handled directly for tiny lambdas.
    if(!deltaSse)return deltaRate<0;
    constexpr int64_t exact=INT64_C(1)<<53;
    CHECK(deltaRate<=-exact || deltaRate>=exact || deltaSse<=-exact || deltaSse>=exact,"TU metric outside exact double inputs");
    return std::fma(double(deltaRate),lambda,std::ldexp(double(deltaSse),15))<0;
  }
  bool choose(TrQuant &transform,TransformUnit &tu,CompID c,const QpParam &qp,TCoeff &absSum,
              const Ctx &entry,const CPelBuf &pred,bool mapPred,Reshape &reshape,bool useTrueSource,bool hasTemporalSource)
  {
    selected=nullptr;
    if(c!=COMP_Y || proposal.owner!=&tu)return false;
    proposal.owner=nullptr;
    const auto &area=tu.blocks[c];const auto *pic=tu.cs->picture;
    const auto actual=pic->getRecoBuf().Y();
    if(area.x+area.width>actual.width || area.y+area.height>actual.height)return false;
    const CPelBuf org=useTrueSource?pic->getTrueOrigBuf(area):pic->getOrigBuf(area);
#if JVET_BJUT_TS_R58
    const unsigned policy=referencePolicy();
    const bool assess=policy!=0;
    const CPelBuf temporal=assess && hasTemporalSource?pic->getFilteredOrigBuf(area):org;
    const bool sampleMoment=assess && trace() && scored<48;
#else
    (void)hasTemporalSource;
#endif
    const auto rng=tu.cu->slice->setNewClipRange(true,&reshape.m_fwdLUT,c);
    const bool inverse=tu.cu->slice->m_lmcsEnabledFlag;
    const double lambda=tu.cu->slice->getLambdas()[c];
#if JVET_BJUT_TS_R56
    const bool switched=CoeffCodingContext::getSwitchCondition(*tu.cu,ChannelType::LUMA);
    const bool nst=TU::getNstIdx(tu,c)!=0;
    const CtxSet *sig=nst?Ctx::SigFlagNST:switched?Ctx::SigFlagCtxSetSwitch:Ctx::SigFlag;
    const CtxSet *gt=nst?Ctx::GtxFlagNST:switched?Ctx::GtxFlagCtxSetSwitch:Ctx::GtxFlag;
    const CtxSet &group=(switched?Ctx::SigCoeffGroupCtxSetSwitch:Ctx::SigCoeffGroup)[0];
#endif
    auto evaluate=[&](Scored &r)
    {
      r.hasSigns=transform.prdCoeffSigns(tu,c,mapPred?&reshape.m_fwdLUT:nullptr);
      r.residual.resize(area.area());PelBuf res(r.residual.data(),area.width,area.height);
      transform.invTransformNxN(tu,c,res,qp,r.hasSigns);
      int64_t sse=0;
#if JVET_BJUT_TS_R58
      int64_t fsse=0,moment=0,noise=0;
#endif
      for(unsigned y=0;y<area.height;++y)for(unsigned x=0;x<area.width;++x){
        const int p=mapPred?reshape.m_fwdLUT[pred.at(x,y)]:pred.at(x,y);
        const int v=std::clamp(p+int(res.at(x,y)),rng.min,rng.max);
        const int encoded=inverse?reshape.m_invLUT[v]:v;
        int64_t e=encoded-org.at(x,y);sse+=e*e;
#if JVET_BJUT_TS_R58
        if(assess){
          const int target=temporal.at(x,y);
          int64_t ef=encoded-target,sourceDelta=org.at(x,y)-target;
          fsse+=ef*ef;
          if(&r==&first)noise+=sourceDelta*sourceDelta;
          if(sampleMoment)moment+=2*int64_t(encoded)*sourceDelta;
        }
#endif
      }
      r.distortion=sse;
#if JVET_BJUT_TS_R58
      r.filteredDistortion=assess?fsse:sse;r.moment=moment;r.sourceNoise=noise;
#endif
      auto price=[&](){
        estimator.getCtx().setBaseLevel(entry.getBaseLevel());estimator.resetBits();estimator.countWithUpdate(true);
        writer.residual_coding_coef(tu,c,nullptr);writer.residual_coding_sign(tu,c);return estimator.getEstFracBits();
      };
#if JVET_BJUT_TS_R56
      auto &to=static_cast<CtxStore<BinProbModel_Std>&>(estimator.getCtx());
      const auto &from=static_cast<const CtxStore<BinProbModel_Std>&>(entry);
      to.copyFrom(from,group);to.copyFrom(from,Ctx::SignPredFlag[0]);
      for(int i=0;i<6;i+=2)to.copyFrom(from,sig[i]);
      for(int i=0;i<8;i+=2)to.copyFrom(from,gt[i]);
      estimator.getCtx().getGRAdaptStats(unsigned(c))=entry.getGRAdaptStats(unsigned(c));
      r.rate=price();
      if(TsSignMarginFast::checking()){
        estimator.getCtx()=entry;CHECK(r.rate!=price(),"projected estimator differs from complete native context copy");
      }
#else
      estimator.getCtx()=entry;r.rate=price();
#endif
    };
    evaluate(first);
    if(!first.hasSigns){selected=&first;return option()!=3;}
    const unsigned count=tu.numPredAreaSigns[c],numFlags=count&65535u;
    uint8_t *signs=tu.getSignsPredArea(c);flags.assign(signs,signs+numFlags);
#if JVET_BJUT_TS_R48 && !(JVET_BJUT_TS_R73_LAYOUT & 2)
    const auto oldClass=tu.signMarginClass[c];
#endif
    auto q=tu.getCoeffs(c);
    for(auto &e:proposal.edits)std::swap(q.buf[e.first],e.second);
    evaluate(second);
    tu.terminalRefineRate=int64_t(second.rate)-int64_t(first.rate);
    tu.terminalRefineSse=second.distortion-first.distortion;
    bool preferred=lower(tu.terminalRefineRate,tu.terminalRefineSse,lambda);
#if JVET_BJUT_TS_R58
    tu.terminalFilteredDelta=second.filteredDistortion-first.filteredDistortion;tu.terminalSourceNoise=first.sourceNoise;
    const bool usingFiltered=lower(tu.terminalRefineRate,tu.terminalFilteredDelta,lambda);
    const bool referenceSafe=preferred && tu.terminalFilteredDelta<=0;
    const bool pareto=preferred && tu.terminalRefineRate<=0 && tu.terminalRefineSse<=0;
    tu.terminalRefineGoals=uint8_t(preferred+2*usingFiltered+4*referenceSafe+8*pareto);
    const bool policySelect=policy==1?usingFiltered:policy==2?referenceSafe:policy==3?pareto:policy==4?(preferred && tu.terminalRefineSse<=0):preferred;
    if(sampleMoment){
      CHECK(tu.terminalFilteredDelta-tu.terminalRefineSse!=second.moment-first.moment,"reference target cross-term differs");
      std::fprintf(stderr,"R58_CHECK %lld %lld %lld %lld %a %u %u %u\n",(long long)tu.terminalRefineRate,
        (long long)tu.terminalRefineSse,(long long)tu.terminalFilteredDelta,(long long)(second.moment-first.moment),
        lambda,unsigned(tu.terminalRefineGoals),policy,unsigned(policySelect));
    }
    preferred=policySelect;
#endif
    const bool useSecond=preferred && option()!=2;
    tu.terminalRefineStatus=useSecond?2:1;
    if(trace())
    {
      ++scored;won+=useSecond;
      unsigned key=unsigned(useSecond)+2*unsigned(tu.cu->predMode==MODE_INTRA)+4*unsigned(mapPred);
      if(sampled[key]++<12)
        std::fprintf(stderr,"R54_TEST %llu %llu %lld %lld %a %u\n",(unsigned long long)first.rate,
          (unsigned long long)second.rate,(long long)first.distortion,(long long)second.distortion,lambda,unsigned(lower(tu.terminalRefineRate,tu.terminalRefineSse,lambda)));
    }
    if(useSecond)
    {
      absSum=proposal.absSum;selected=&second;
    }
    else
    {
      for(auto &e:proposal.edits)std::swap(q.buf[e.first],e.second);
      std::copy(flags.begin(),flags.end(),signs);tu.numPredAreaSigns[c]=count;selected=&first;
#if JVET_BJUT_TS_R48 && !(JVET_BJUT_TS_R73_LAYOUT & 2)
      tu.signMarginClass[c]=oldClass;
#endif
    }
    return option()!=3;
  }
  void copyResidual(PelBuf &output) const
  {
    CHECK(!selected || selected->residual.size()!=output.area(),"Invalid selected terminal residual");
    output.copyFrom(CPelBuf(selected->residual.data(),output.width,output.height));
  }
};
inline Evaluator &worker(){static thread_local Evaluator e;return e;}
}
