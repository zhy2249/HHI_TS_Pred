#pragma once
#include "CodingStructure.h"
#include "Picture.h"
#include "TsResidualFamilies.h"
#include "TsTemporalEvidence.h"
#if JVET_BJUT_TS_R69
#include "TsTemporalOnline.h"
#endif
#include "TsTemporalPartition.h"
#if JVET_BJUT_TS_R82
#include "TsTwoReference.h"
#endif
#if JVET_BJUT_TS_R85
#include "TsBracketOdds.h"
#endif
#if JVET_BJUT_TS_R87
#include "TsSuffixOdds.h"
#endif
#if JVET_BJUT_TS_R89
#include "TsGroupOdds.h"
#endif
#if JVET_BJUT_TS_R92
#include "TsCausalGate.h"
#endif
#if JVET_BJUT_TS_R100
#include "TsPrefixScore.h"
#endif
#if JVET_BJUT_TS_R109
#include "TsRankBounds.h"
#endif
#if JVET_BJUT_TS_R114
#include "TsBracketHistory.h"
#endif
#if JVET_BJUT_TS_R122
#include "TsExposure.h"
#endif
#if JVET_BJUT_TS_R123
#include "UnitTools.h"
#endif
#if JVET_BJUT_TS_R126
#include "TsStrongNeighbour.h"
#endif
#if JVET_BJUT_TS_R136
#include "TsBorderOdds.h"
#endif
#if JVET_BJUT_TS_R142
#include "TsForcedBreak.h"
#endif
#if (JVET_BJUT_TS_R74_IMPL & 1)
#include "TsSupportWords.h"
#endif
#include <cstdlib>

namespace TsTemporal
{
inline unsigned encodeMask(const char *name)
{
  const char *s=std::getenv(name);
  if(!s || !*s)return 0;
  CHECK(s[0]<'0' || s[0]>'7' || s[1],"temporal syntax expects a three-bit mask (0..7)");
  return unsigned(s[0]-'0');
}
struct Sites
{
  unsigned x,y,X,Y;
  unsigned size() const {return (X-x)*(Y-y);}
};
struct Stream
{
  History *current=nullptr;
#if JVET_BJUT_TS_R114
  TsBracketHistory::Scores *directionScores = nullptr;
#endif
#if JVET_BJUT_TS_R122
  TsExposure::Unit support;
#endif
  const History *prior=nullptr;
#if JVET_BJUT_TS_R82
  const History *older=nullptr;
#endif
#if JVET_BJUT_TS_R85
  TsBracketOdds::Bracket bracket;
#endif
  unsigned mask=0;
  const CodingStructure *cs=nullptr;
  static unsigned cell(unsigned x,unsigned step){return (x+step-1)/step;}
  void enter(CodingStructure &structure,unsigned address)
  {
    CHECK(current,"overlapping final CTU");
    mask=structure.sps->m_tsTemporalMask;
#if JVET_BJUT_TS_R82
    older=nullptr;
#endif
#if JVET_BJUT_TS_R85
    bracket = {};
#endif
    auto &pic=*structure.picture;
    if(!(mask&6)){
      if(!address)pic.temporalAmplitude.complete=false;
      return;
    }
    CHECK(structure.pcv->chrFormat!=ChromaFormat::_420 || structure.sps->m_numSubPics!=1 ||
          structure.sps->m_entropyCodingSyncEnabledFlag || structure.pps->getNumTiles()!=1 ||
          structure.pps->m_numSlicesInPic!=1,"R66 temporal coding requires the single-slice, single-tile 4:2:0 profile");
    cs=&structure;current=&pic.temporalAmplitude;prior=nullptr;
#if JVET_BJUT_TS_R122
    support = {};
    if (!address) current->exposure = {};
#endif
#if JVET_BJUT_TS_R131
    if (!address) current->endpoint = {};
#endif
#if JVET_BJUT_TS_R142
    if (!address) current->borderScore = 0;
#endif
#if JVET_BJUT_TS_R123
    if (!address && structure.sps->m_tsRaVersion >= 123 && structure.slice->isIntra())
      current->survival = {};
#endif
    const auto &slice=*cs->slice;
    if(!slice.isIntra() && !slice.isIRAP())
      for(unsigned l=0;l<2;++l)for(int i=0;i<slice.m_numRefIdx[l];++i){
        const auto *r=slice.getRefPic(RefPicList(l),i);
        if(!r || r->m_layerId!=pic.m_layerId)continue;
#if JVET_BJUT_TS_R85
        if (structure.sps->m_tsRaVersion >= 85)
        {
          const auto &h = r->temporalAmplitude;
          if (h.complete && h.poc == r->m_poc && h.width == pic.Y().width && h.height == pic.Y().height)
            bracket.consider(h, pic.m_poc);
        }
#endif
        if(r->m_poc==pic.m_poc-1){
          const auto &old=r->temporalAmplitude;
          if(old.complete && old.poc==r->m_poc && old.width==pic.Y().width && old.height==pic.Y().height)prior=&old;
        }
#if JVET_BJUT_TS_R82
        else if(structure.sps->m_tsTwoReferenceSkip && r->m_poc==pic.m_poc-2){
          const auto &old=r->temporalAmplitude;
          if(old.complete && old.poc==r->m_poc && old.width==pic.Y().width && old.height==pic.Y().height)older=&old;
        }
#endif
      }
#if JVET_BJUT_TS_R85
    bracket.finish(pic.m_poc);
#endif
    if(!address){
      current->poc=pic.m_poc;current->width=pic.Y().width;current->height=pic.Y().height;
      current->stride=cell(current->width,4);current->level.assign(current->stride*cell(current->height,4),0);
#if (JVET_BJUT_TS_R74_IMPL & 1)
      current->wordStride=(current->stride+63)/64;
      current->occupied.assign(current->wordStride*cell(current->height,4),0);
#elif JVET_BJUT_TS_R82
      current->wordStride=0;
#endif
      current->evidence=prior?prior->evidence:decltype(current->evidence){};
#if JVET_BJUT_TS_R92
      // Local contrast has a picture-specific sign. Never inherit it from the DPB.
      current->edgeEvidence={};
#endif
#if JVET_BJUT_TS_R69
      current->online=structure.sps->m_tsOnlineSkip && (mask&4);
      if(current->online){
        if(prior && prior->online){current->skipBanks=prior->skipBanks;current->skipOuter=prior->skipOuter;}
        else{current->skipBanks={};current->skipOuter=0;}
      }
#endif
      current->nextCtu=0;current->complete=false;
    }
    CHECK(current->poc!=pic.m_poc || current->nextCtu!=address,"R66 requires raster-ordered final CTUs");
  }
  void leave(bool completeCtu)
  {
    if(current && completeCtu){
      ++current->nextCtu;current->complete=current->nextCtu==cs->pcv->sizeInCtus;
#if JVET_BJUT_TS_R82 && !(JVET_BJUT_TS_R74_IMPL & 1)
      if(current->complete && cs->sps->m_tsTwoReferenceSkip)TsTwoReference::pack(*current);
#endif
    }
    else if(current)current->complete=false;
    current=nullptr;cs=nullptr;prior=nullptr;mask=0;coefficientSlots=nullptr;
#if JVET_BJUT_TS_R114
    directionScores = nullptr;
#endif
#if !(JVET_BJUT_TS_R74_IMPL & 2)
    gateOverride=0;
#endif
  }
  Sites sites(const CompArea &a) const
  {
    const unsigned step=a.compID==COMP_Y?4:2;
    const unsigned sx=getComponentScaleX(a.compID,ChromaFormat::_420),sy=getComponentScaleY(a.compID,ChromaFormat::_420);
    const unsigned width=(current->width+(1u<<sx)-1)>>sx,height=(current->height+(1u<<sy)-1)>>sy;
    return {cell(std::min(unsigned(a.x),width),step),cell(std::min(unsigned(a.y),height),step),
            cell(std::min(unsigned(a.x)+a.width,width),step),cell(std::min(unsigned(a.y)+a.height,height),step)};
  }
  struct Counts {unsigned nonzero=0,larger=0;};
  Counts count(const Sites &r,unsigned component,bool united=false) const
  {
    Counts v;
#if (JVET_BJUT_TS_R74_IMPL & 1)
    if(united){
      v.nonzero=TsSupportWords::count(prior->occupied,prior->wordStride,r.x,r.y,r.X,r.Y);
      return v;
    }
#endif
    for(unsigned y=r.y;y<r.Y;++y){
      const uint8_t *p=prior->level.data()+y*prior->stride+r.x;
      for(unsigned x=r.x;x<r.X;++x){
        const unsigned a=*p++;
        if(united)v.nonzero+=a!=0;
        else{const unsigned q=(a>>(2*component))&3;v.nonzero+=q!=0;v.larger+=q>1;}
      }
    }
    return v;
  }
  void beginCoefficients(const TransformUnit &tu,CompID c)
  {
    if(!prior || !(mask&2))return;
    const auto r=sites(tu.blocks[c]);const unsigned n=r.size();if(!n)return;
    const bool skipSyntax=tu.mtsIdx[c]==MtsType::SKIP && !cs->slice->m_tsResidualCodingDisabledFlag;
    unsigned cls=0;
    if(!sharedClass[skipSyntax?0:c==COMP_Y?1:2]){
      const auto v=count(r,unsigned(c));
      cls=2*v.nonzero<=n?0:2*v.larger<=n?1:2;
    }
    static const auto curves=[](){
      std::array<std::vector<uint8_t>,3> maps;
      const auto family=tsResidualFamilies();
      for(unsigned k=0;k<3;++k){
        auto &m=maps[k];m.assign(family.size(),0);
        for(unsigned i=0;i<family.size();++i)if(family[i]>=0)m[i]=slots[coefficientShift[family[i]][k]+255];
      }
      return maps;
    }();
    coefficientSlots=curves[cls].data();
  }
  void saveCoefficients(const TransformUnit &tu,CompID c)
  {
    coefficientSlots=nullptr;
    const auto r=sites(tu.blocks[c]);if(!r.size())return;
    // A reference coded with the gate alone may later be used by a stream
    // that also enables coefficient conditioning. Keep its complete peaks.
#if (JVET_BJUT_TS_R74_IMPL & 1)
    unsigned peak=0;
    const auto q=tu.getCoeffs(c);
    for(unsigned y=0;y<q.height && peak<2;++y){
      const auto *p=q.buf+y*q.stride;
      for(unsigned x=0;x<q.width;++x){
        if(p[x]>1 || p[x]<-1){peak=2;break;}
        peak|=unsigned(p[x]!=0);
      }
    }
    if(!peak)return;
    TsSupportWords::mark(current->occupied,current->wordStride,r.x,r.y,r.X,r.Y);
#else
    unsigned peak=1;
    const auto q=tu.getCoeffs(c);
    for(unsigned y=0;y<q.height && peak==1;++y){
      const auto *p=q.buf+y*q.stride;
      for(unsigned x=0;x<q.width;++x)if(p[x]>1 || p[x]<-1){peak=2;break;}
    }
#endif
    const uint8_t value=uint8_t(peak<<(2*unsigned(c)));
    for(unsigned y=r.y;y<r.Y;++y){
      auto *p=current->level.data()+y*current->stride+r.x;
      for(unsigned x=r.x;x<r.X;++x)*p++|=value;
    }
  }
};
inline thread_local Stream active;

struct CtuScope
{
  bool complete=false;
  CtuScope(CodingStructure &cs,unsigned address){active.enter(cs,address);}
#if JVET_BJUT_TS_R114
  void attach(TsBracketHistory::History &history, const Slice &slice, unsigned address)
  {
    active.directionScores = history.begin(slice.m_nuhLayerId, slice.m_uiTLayer,
      slice.m_eNalUnitType == NAL_UNIT_CODED_SLICE_RASL,
      active.current && active.cs->sps->m_tsRaVersion >= 114,
      slice.isIRAP(), slice.m_eNalUnitType == NAL_UNIT_CODED_SLICE_STSA, address == 0);
  }
#endif
  ~CtuScope(){active.leave(complete);}
};
template<class F> inline void coefficients(const TransformUnit &tu,CompID c,F emit)
{
  if(!active.current || (c==COMP_Cr && tu.jointCbCr==3)){emit();return;}
  active.beginCoefficients(tu,c);
  emit();
  active.saveCoefficients(tu,c);
}
struct Price : private ProbModelTables
{
  static int64_t at(unsigned row,unsigned bit){return m_binFracBits[row].intBits[bit];}
};
template<class F> inline unsigned emitRow(Ctx &ctx,unsigned id,unsigned native,unsigned row,F emit)
{
  if(native==row)return emit();
#if (JVET_BJUT_TS_R74_IMPL & 2)
  auto &model=static_cast<CtxStore<BinProbModel_Std>&>(ctx)[id];
  const auto originalWeight=model.getAdaptRateWeight();
  const auto originalStates=model.getStateUsed();
  const uint16_t p=uint16_t(64*row+32);
  model.setAdaptRateWeight(18);model.setStateUsed({p,p});
  try{
    const unsigned value=emit();
    model.setAdaptRateWeight(originalWeight);
    return value;
  }catch(...){
    model.setAdaptRateWeight(originalWeight);model.setStateUsed(originalStates);throw;
  }
#else
  (void)ctx;(void)id;
  const unsigned saved=gateOverride;
  gateOverride=row+1;
  try{const unsigned value=emit();gateOverride=saved;return value;}
  catch(...){gateOverride=saved;throw;}
#endif
}
#if JVET_BJUT_TS_R109
struct RankPrefix
{
  TsRankBounds::Group group;
  const bool enabled;

  explicit RankPrefix(BdpcmMode mode)
    : enabled(mode == BdpcmMode::NONE && active.current && active.cs->sps->m_tsRaVersion >= 109)
  {}

  template<class Context, class F>
  unsigned bin(Ctx &ctx, unsigned id, const Context &c, const TCoeff *coeff, int scan, F emit)
  {
    if (!enabled) return emit();
    const unsigned bucket = group.select(c, coeff, scan);
    if (!bucket) return emit();
    const auto &model = static_cast<const CtxStore<BinProbModel_Std> &>(ctx)[id];
    const unsigned base = arithmeticRow(id, model.state_est());
    const unsigned target = TsRankBounds::rows[bucket - 1][base];
    return emitRow(ctx, id, base, target, emit);
  }

  void store(unsigned greater, unsigned parity)
  {
    if (enabled) group.store(greater, parity);
  }
};
#endif
#if JVET_BJUT_TS_R89
template<class Groups, class F>
inline unsigned groupPresence(Ctx &ctx, Groups &groups, F emit)
{
  if (!active.current || active.cs->sps->m_tsRaVersion < 89 || !groups.noneBeforeCurrent())
    return emit();
  const int k = groups.lastSubSet() - (groups.minSubPos() >> groups.log2CGSize());
  if (k < 1 || k > 63)
    return emit();
  const unsigned id = groups.sigGroupCtxId(true);
  const auto &model = static_cast<const CtxStore<BinProbModel_Std> &>(ctx)[id];
  const unsigned base = arithmeticRow(id, model.state_est());
  return emitRow(ctx, id, base, TsGroupOdds::rows[TsGroupOdds::pool[k - 1]][base], emit);
}
#endif
#if JVET_BJUT_TS_R87
// Both endpoints enter only at explicit regular TS significance bins. If
// every remaining symbol is zero, budget-k must still admit the inferred bin.
template<class F>
inline unsigned suffix(Ctx &ctx, unsigned id, int seen, int k, int budget, F emit)
{
  if (seen || k < 1 || k > 15 || budget < k + 4 || !active.current || active.cs->sps->m_tsRaVersion < 87)
    return emit();
  const auto &model = static_cast<const CtxStore<BinProbModel_Std> &>(ctx)[id];
  const unsigned base = arithmeticRow(id, model.state_est());
  return emitRow(ctx, id, base, TsSuffixOdds::rows[k - 1][base], emit);
}
#endif
#if JVET_BJUT_TS_R100
struct StoppedPrefix
{
  int score = 0;

  template<class F>
  unsigned bin(Ctx &ctx, unsigned id, int seen, int k, int budget, F emit)
  {
    if (!active.current || active.cs->sps->m_tsRaVersion < 100)
      return suffix(ctx, id, seen, k, budget, emit);

    const auto &model = static_cast<const CtxStore<BinProbModel_Std> &>(ctx)[id];
    if (!seen)
    {
      // Read the effective row inside the R87 override, before updating
      // the native context. Both endpoints observe this exact row.
      return suffix(ctx, id, seen, k, budget, [&]() -> unsigned {
        const unsigned row = arithmeticRow(id, model.state_est());
        const unsigned value = emit();
        score = TsPrefixScore::observe(score, row, value);
        return value;
      });
    }
    const unsigned base = arithmeticRow(id, model.state_est());
    const unsigned adjusted = TsPrefixScore::project(base, score, active.cs->sps->m_tsRaVersion == 102);
    return emitRow(ctx, id, base, adjusted, emit);
  }
};
#endif
#if JVET_BJUT_TS_R69
template<class F> inline unsigned onlineSkip(Ctx &ctx,unsigned id,const CompArea &area,F emit)
{
  const auto region=active.sites(area);
  const unsigned n=region.size();
  if(!n)return emit();
  const auto &model=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
  const unsigned raw=model.state_est();
  unsigned band=5,child=raw,reference=raw;
#if JVET_BJUT_TS_R82
  unsigned recentSupport=0,olderSupport=0;
#endif
  if(active.prior){
#if JVET_BJUT_TS_R82
    const unsigned k=TsTwoReference::area(*active.prior,region);
    if(active.older){
      recentSupport=k;
      olderSupport=TsTwoReference::area(*active.older,region);
    }
#else
    const unsigned k=active.count(region,0,true).nonzero;
#endif
    band=k==0?0:k==n?4:2*k<n?1:2*k==n?2:3;
    const unsigned slot=slots[gateShift[0][band]+255];
    if(slot)child=rows[slot][raw];
    reference=TsTemporalOnline::combine(raw,child,active.current->evidence[0][band]);
  }
  auto &state=*active.current;
  const int logArea = std::min(10,floorLog2(n));
  auto &bank=state.skipBanks[band][logArea];
  const auto &t=TsTemporalOnline::Prices::at(raw);
  const unsigned learned=TsTemporalOnline::forecast(bank,t);
  const unsigned baseRow=TsTemporalOnline::combine(reference,learned,state.skipOuter);
#if JVET_BJUT_TS_R82
  const unsigned twoRow=TsTwoReference::select(baseRow,recentSupport,olderSupport);
#if JVET_BJUT_TS_R85
#if JVET_BJUT_TS_R131
  const unsigned endpoint = active.bracket.group(band, region);
  const unsigned bracketRow = endpoint < 7 ? TsBracketOdds::rows[endpoint][twoRow] : twoRow;
#else
  const unsigned bracketRow=active.bracket.select(twoRow,band,region);
#endif
#if JVET_BJUT_TS_R86
  unsigned row=active.cs->sps->m_tsRaVersion >= 86
      ? TsBracketOdds::edge(bracketRow,id-Ctx::SkipFlag.Offset,state,region) : bracketRow;
#else
  const unsigned row=bracketRow;
#endif
#else
  const unsigned row=twoRow;
#endif
#else
  const unsigned row=baseRow;
#endif
#if JVET_BJUT_TS_R114
  // Compare two complete alternatives after the same spatial adjustment.
  const unsigned original = row;
  int64_t *score = nullptr;
  unsigned edgeOnly = original;
  if (active.directionScores && bracketRow != twoRow)
  {
    edgeOnly = TsBracketOdds::edge(twoRow, id-Ctx::SkipFlag.Offset, state, region);
    if (edgeOnly != original)
    {
      score = &(*active.directionScores)[original > edgeOnly];
      row = TsTemporalOnline::combine(edgeOnly, original, *score);
    }
  }
#endif
#if JVET_BJUT_TS_R131
  // At fixed prior evidence, count the completely silent reference
  // regions. Include the current area, never the current skip bin.
  if (active.cs->sps->m_tsRaVersion >= 131 && endpoint < 7 && n <= 1024)
  {
    constexpr int slope = 7165;
    constexpr int multiplicity[7] = {2,1,1,0,2,1,0};
    row = TsExposure::shifted(state.endpoint[endpoint], row, 64 * logArea, slope * multiplicity[endpoint]);
  }
#endif
#if JVET_BJUT_TS_R136
#if JVET_BJUT_TS_R142
  unsigned borderIndex = 0;
#endif
  if (active.cs->sps->m_tsRaVersion >= 136)
#if JVET_BJUT_TS_R142
  {
    // One set of side reads serves the base and the alternative.
    const unsigned skip = id - Ctx::SkipFlag.Offset;
    if (skip <= 2) borderIndex = TsBorderOdds::index(state, region, skip);
    if (skip < 2) row = TsBorderOdds::project(row, TsBorderOdds::table[borderIndex]);
  }
#else
    row = TsBorderOdds::select(row, id - Ctx::SkipFlag.Offset, state, region);
#endif
#endif
#if JVET_BJUT_TS_R142
  const unsigned borderBase = row;
  const unsigned borderFull = active.cs->sps->m_tsRaVersion >= 142
    ? TsForcedBreak::alternative(row, borderIndex) : row;
  if (borderFull != borderBase)
    row = TsTemporalOnline::combine(borderBase, borderFull, state.borderScore);
#endif
  const unsigned value=emitRow(ctx,id,raw,row,emit);
#if JVET_BJUT_TS_R114
  if (score)
    *score = TsTemporalEvidence::advance(*score, Price::at(edgeOnly,value)-Price::at(original,value));
#endif
#if JVET_BJUT_TS_R142
  // The decision uses only earlier bins. Update both expert costs
  // with the actual skip value, independently of the blended row.
  if (borderFull != borderBase)
    state.borderScore = TsTemporalEvidence::advance(state.borderScore,
      Price::at(borderBase, value) - Price::at(borderFull, value));
#endif
  if(band<5)state.evidence[0][band]=TsTemporalEvidence::advance(state.evidence[0][band],Price::at(raw,value)-Price::at(child,value));
  TsTemporalOnline::update(bank,t,value);
  state.skipOuter=TsTemporalEvidence::advance(state.skipOuter,Price::at(reference,value)-Price::at(learned,value));
  return value;
}
#endif
template<class F> inline unsigned baseGate(Ctx &ctx,unsigned id,const CompArea &area,unsigned family,F emit)
{
#if JVET_BJUT_TS_R69
  if(family==0 && active.current && active.current->online)return onlineSkip(ctx,id,area,emit);
#endif
  if(!active.prior || !(active.mask&4) || unusedGate[family])return emit();
  const auto region=active.sites(area);const unsigned n=region.size();if(!n)return emit();
  const unsigned k=active.count(region,unsigned(area.compID),family<2).nonzero;
  const unsigned band=k==0?0:k==n?4:2*k<n?1:2*k==n?2:3;
  const unsigned slot=slots[gateShift[family][band]+255];
  if(!slot)return emit();
  const auto &model=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
  const unsigned raw=model.state_est(),child=rows[slot][raw];
  if(raw==child)return emit();
  auto &s=active.current->evidence[family][band];const uint64_t w=TsTemporalEvidence::weight(s);
#if JVET_BJUT_TS_R92
  const unsigned row=TsTemporalEvidence::blend(raw,child,w);
#else
  constexpr uint64_t W=uint64_t(1)<<24;
  const uint64_t mixture=(W-w)*(raw*64+32)+w*(child*64+32);
  const unsigned row=unsigned((mixture+W/2)/W)>>6;
#endif
  const unsigned value=emitRow(ctx,id,raw,row,emit);
  s=TsTemporalEvidence::advance(s,Price::at(raw,value)-Price::at(child,value));
  return value;
}

template<class F> inline unsigned gate(Ctx &ctx,unsigned id,const CompArea &area,unsigned family,F emit)
{
#if JVET_BJUT_TS_R92
  if (family && active.current && active.cs->sps->m_tsRaVersion >= 92)
  {
    const unsigned f = std::min(family - 1, 2u);
    const auto region = active.sites(area);
    const unsigned code = TsCausalGate::evidence(*active.current,region,f);
    if (code)
    {
      return baseGate(ctx,id,area,family,[&]() -> unsigned {
        const auto &model = static_cast<const CtxStore<BinProbModel_Std> &>(ctx)[id];
        const unsigned base = arithmeticRow(id,model.state_est());
        const unsigned child = TsCausalGate::rows[5*f+code-1][base];
        if (base == child) return emit();
        auto &score = active.current->edgeEvidence[f];
        const unsigned row = TsTemporalOnline::combine(base,child,score);
        const unsigned value = emitRow(ctx,id,base,row,emit);
        score = TsTemporalEvidence::advance(score,Price::at(base,value)-Price::at(child,value));
        return value;
      });
    }
  }
#endif
  return baseGate(ctx,id,area,family,emit);
}
#if JVET_BJUT_TS_R122
// Only final syntax visits have active.current. No RDO estimate, future
// component flag, joint-chroma decision or transform choice is consulted.
inline void beginSupport(const TransformUnit &tu, bool intra)
{
  if (!active.current) return;
  auto &unit = active.support;
  unit = {};
  const auto &sps = *active.cs->sps;
  if (sps.m_tsRaVersion < 122 || tu.depth || tu.cu->sbtInfo || !sps.m_transformSkipEnabledFlag)
    return;
  CHECK(unsigned(sps.m_log2MaxTransformSkipBlockSize) > 5, "Unsupported R122 transform-skip size");
  unit.limit = 1u << sps.m_log2MaxTransformSkipBlockSize;
  unit.offset = active.cs->slice->isIntra() ? 10 : intra ? 0 : 5;
}

template<class F>
inline unsigned supportBin(Ctx &ctx, unsigned id, const CompArea &a, BdpcmMode bdpcm, F emit)
{
  auto &unit = active.support;
  if (!active.current || !unit.limit) return emit();
  const unsigned c = unsigned(a.compID);
  unsigned y;
  if (bdpcm == BdpcmMode::NONE && a.width <= unit.limit && a.height <= unit.limit)
  {
    const unsigned group = unit.slot(c);
    auto &s = active.current->exposure[group];
    const auto &model = static_cast<const CtxStore<BinProbModel_Std> &>(ctx)[id];
    const unsigned base = arithmeticRow(id, model.state_est());
    const unsigned child = group < 10 ? TsExposure::rows[group][base] : base;
    const unsigned level = child == base ? base : TsTemporalOnline::combine(base, child, s.score);
    const unsigned x = 64 * (floorLog2(a.width) + floorLog2(a.height));
    const unsigned areaRow = TsExposure::shifted(s, level, x, TsExposure::slope[group]);
    unsigned row = areaRow;
#if JVET_BJUT_TS_R123
    if (group >= 11 && active.cs->sps->m_tsRaVersion >= 123 && CS::isDualITree(*active.cs))
      row = TsExposure::chroma(*active.current, active.sites(a), group - 11, x / 64, areaRow);
#endif
#if JVET_BJUT_TS_R126
    if (active.cs->sps->m_tsRaVersion >= 126 && TsStrongDelta::enabled[group])
      row = TsStrongNeighbour::adjust(*active.current, active.sites(a), c, group, row);
#endif
    y = emitRow(ctx, id, base, row, emit);
    if (child != base)
      s.score = TsTemporalEvidence::advance(s.score, Price::at(base, y) - Price::at(child, y));
  }
  else
    y = emit();
  if (c) unit.seen |= y;
  return y;
}
#endif
}
