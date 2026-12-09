/* The copyright in this software is being made available under the BSD
 * License, included below. This software may be subject to other third party
 * and contributor rights, including patent rights, and no such rights are
 * granted under this license.
 *
 * Copyright (c) 2010-2023, ITU/ISO/IEC
 * All rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions are met:
 *
 *  * Redistributions of source code must retain the above copyright notice,
 *    this list of conditions and the following disclaimer.
 *  * Redistributions in binary form must reproduce the above copyright notice,
 *    this list of conditions and the following disclaimer in the documentation
 *    and/or other materials provided with the distribution.
 *  * Neither the name of the ITU/ISO/IEC nor the names of its contributors may
 *    be used to endorse or promote products derived from this software without
 *    specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
 * AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
 * IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
 * ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS
 * BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
 * CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
 * SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
 * INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
 * CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
 * ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF
 * THE POSSIBILITY OF SUCH DAMAGE.
 */

/** \file     ContextModelling.cpp
    \brief    Classes providing probability descriptions and contexts
*/

#include <algorithm>

#include "ContextModelling.h"
#include "UnitTools.h"
#include "CodingStructure.h"
#include "Picture.h"
#if JVET_BJUT_TS_FIXED_PREDICTOR
#include "TsVirtualCoding.h"
#include "TsR2Stats.h"
#include "TsR3Stats.h"
#include "TsR4Stats.h"
#include "TsR5Stats.h"
#include "TsR6Stats.h"
#include "TsR8Stats.h"
#include "TsR9Stats.h"
#include "TsR10Stats.h"
#include "TsR11Stats.h"
#include "TsR12Stats.h"
#include "TsR13Stats.h"
#include "TsR14Stats.h"
#include "TsR12Exact.h"
#include "TsRateReplay.h"
#include <sstream>
#endif

const int CoeffCodingContext::prefixCtx[] = { 0, 0, 0, 3, 6, 10, 15, 21, 28 };

CoeffCodingContext::CoeffCodingContext(const TransformUnit &tu, CompID component, bool signHide, const BdpcmMode bdpcm)
  : m_compID(component)
  , m_chType(toChannelType(m_compID))
  , m_nstIdx(TU::getNstIdx(tu, m_compID))
  , m_width(tu.block(m_compID).width)
  , m_height(tu.block(m_compID).height)
  , m_log2CGWidth(g_log2TxSubblockSize[floorLog2(m_width)][floorLog2(m_height)].width)
  , m_log2CGHeight(g_log2TxSubblockSize[floorLog2(m_width)][floorLog2(m_height)].height)
  , m_log2CGSize(m_log2CGWidth + m_log2CGHeight)
  , m_widthInGroups(getNonzeroTuSize(m_width) >> m_log2CGWidth)
  , m_heightInGroups(getNonzeroTuSize(m_height) >> m_log2CGHeight)
  , m_log2BlockWidth((unsigned)floorLog2(m_width))
  , m_log2BlockHeight((unsigned)floorLog2(m_height))
  , m_maxNumCoeff(m_width * m_height)
  , m_signHiding(signHide)
  , m_extendedPrecision(tu.cs->sps->m_spsRangeExtension.m_extendedPrecisionProcessingFlag)
  , m_maxLog2TrDynamicRange(tu.cs->sps->getMaxLog2TrDynamicRange(m_chType))
  , m_scan(g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(m_width)]
                      [gp_sizeIdxInfo->idxFrom(m_height)])
  , m_scanCG(g_scanOrder[SCAN_UNGROUPED][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(m_widthInGroups)]
                        [gp_sizeIdxInfo->idxFrom(m_heightInGroups)])
  , m_switchCondition(getSwitchCondition(*tu.cu, m_chType))
  , m_CtxSetLastX((m_switchCondition ? Ctx::LastXCtxSetSwitch : Ctx::LastX)[to_underlying(m_chType)])
  , m_CtxSetLastY((m_switchCondition ? Ctx::LastYCtxSetSwitch : Ctx::LastY)[to_underlying(m_chType)])
  , m_maxLastPosX(g_groupIdx[getNonzeroTuSize(m_width) - 1])
  , m_maxLastPosY(g_groupIdx[getNonzeroTuSize(m_height) - 1])
  , m_lastOffsetX(0)
  , m_lastOffsetY(0)
  , m_lastShiftX(0)
  , m_lastShiftY(0)
  , m_minCoeff(-(1 << tu.cs->sps->getMaxLog2TrDynamicRange(m_chType)))
  , m_maxCoeff((1 << tu.cs->sps->getMaxLog2TrDynamicRange(m_chType)) - 1)
  , m_scanPosLast(-1)
  , m_subSetId(-1)
  , m_subSetPos(-1)
  , m_subSetPosX(-1)
  , m_subSetPosY(-1)
  , m_minSubPos(-1)
  , m_maxSubPos(-1)
  , m_sigGroupCtxId(-1)
  , m_tmplCpSum1(-1)
  , m_tmplCpDiag(-1)
  , m_sigGroupCtxIdSwitch(-1)
  , m_sigGroupCtxIdTSSwitch(-1)
  , m_sigFlagCtxSet { (m_nstIdx              ? Ctx::SigFlagNST
                         : m_switchCondition ? Ctx::SigFlagCtxSetSwitch
                                             : Ctx::SigFlag)[to_underlying(m_chType)],
                      (m_nstIdx              ? Ctx::SigFlagNST
                         : m_switchCondition ? Ctx::SigFlagCtxSetSwitch
                                             : Ctx::SigFlag)[to_underlying(m_chType) + 2],
                      (m_nstIdx              ? Ctx::SigFlagNST
                         : m_switchCondition ? Ctx::SigFlagCtxSetSwitch
                                             : Ctx::SigFlag)[to_underlying(m_chType)],
                      (m_nstIdx              ? Ctx::SigFlagNST
                         : m_switchCondition ? Ctx::SigFlagCtxSetSwitch
                                             : Ctx::SigFlag)[to_underlying(m_chType) + 4] }
  , m_gtxFlagCtxSet { (m_nstIdx              ? Ctx::GtxFlagNST
                         : m_switchCondition ? Ctx::GtxFlagCtxSetSwitch
                                             : Ctx::GtxFlag)[to_underlying(m_chType)],
                      (m_nstIdx              ? Ctx::GtxFlagNST
                         : m_switchCondition ? Ctx::GtxFlagCtxSetSwitch
                                             : Ctx::GtxFlag)[to_underlying(m_chType) + 2],
                      (m_nstIdx              ? Ctx::GtxFlagNST
                         : m_switchCondition ? Ctx::GtxFlagCtxSetSwitch
                                             : Ctx::GtxFlag)[to_underlying(m_chType) + 4],
                      (m_nstIdx              ? Ctx::GtxFlagNST
                         : m_switchCondition ? Ctx::GtxFlagCtxSetSwitch
                                             : Ctx::GtxFlag)[to_underlying(m_chType) + 6] }
  , m_sigGroupCtxIdTS(-1)
  , m_tsSigFlagCtxSet(m_switchCondition ? Ctx::TsSigFlagCtxSetSwitch : Ctx::TsSigFlag)
  , m_tsParFlagCtxSet(m_switchCondition ? Ctx::TsParFlagCtxSetSwitch : Ctx::TsParFlag)
  , m_tsGtxFlagCtxSet(m_switchCondition ? Ctx::TsGtxFlagCtxSetSwitch : Ctx::TsGtxFlag)
  , m_tsLrg1FlagCtxSet(m_switchCondition ? Ctx::TsLrg1FlagCtxSetSwitch : Ctx::TsLrg1Flag)
  , m_tsSignFlagCtxSet(m_switchCondition ? Ctx::TsResidualSignCtxSetSwitch : Ctx::TsResidualSign)
  , m_sigCoeffGroupFlag()
  , m_bdpcm(bdpcm)
  , m_signPredArea()
  , m_numSignsPredArea(0)
{
#if JVET_BJUT_TS_FIXED_PREDICTOR
  m_tsQp = tu.cu->qp;
  m_tsHistoryBins = (m_maxNumCoeff * 7) >> 2;
  m_tsRice = 1 + (tu.cu->slice->m_sps->m_spsRangeExtension.m_tsrcRicePresentFlag &&
                 tu.mtsIdx[component] == MtsType::SKIP ? tu.cu->slice->m_tsrcIndex : 0);
  m_tsPoc = tu.cu->slice->m_poc;
  m_tsTuX=tu.blocks[component].x; m_tsTuY=tu.blocks[component].y;
  m_tsIntra = tu.cu->predMode == MODE_INTRA;
  const int r16Policy = TsFixedPrediction::mode();
  m_tsR16UseReject = r16Policy == TsFixedPrediction::r16PpsMinimaxReject && tu.cu->slice->m_pps->m_picInitQPMinus26 >= 6;
  m_tsR16Active = TsFixedPrediction::r16(r16Policy) && tu.mtsIdx[component] == MtsType::SKIP
                  && !tu.cu->slice->m_tsResidualCodingDisabledFlag && bdpcm == BdpcmMode::NONE
                  && (r16Policy != TsFixedPrediction::r16LumaOnly || isLuma(component))
                  && (r16Policy != TsFixedPrediction::r16ChromaOnly || !isLuma(component))
                  && (r16Policy != TsFixedPrediction::r16InterOnly || tu.cu->predMode == MODE_INTER)
                  && (r16Policy != TsFixedPrediction::r16IntraOnly || tu.cu->predMode == MODE_INTRA)
                  && (r16Policy != TsFixedPrediction::r16IbcOnly || tu.cu->predMode == MODE_IBC)
                  && (r16Policy != TsFixedPrediction::r16NonIbcOnly || tu.cu->predMode != MODE_IBC)
                  && (r16Policy != TsFixedPrediction::r16Pps32 || tu.cu->slice->m_pps->m_picInitQPMinus26 >= 32 - 26);
  if(TsFixedPrediction::r15(TsFixedPrediction::mode()) && tu.mtsIdx[component]==MtsType::SKIP &&
     !tu.cu->slice->m_tsResidualCodingDisabledFlag && bdpcm==BdpcmMode::NONE)
    { m_tsR15Mode=TsFixedPrediction::r15PublicMode(TsFixedPrediction::mode()); }
  if(TsFixedPrediction::r14(TsFixedPrediction::mode()))
  {
    m_tsR14Config=TsFixedPrediction::r14Config(TsFixedPrediction::r14PublicMode(TsFixedPrediction::mode()));
    m_tsR14State=m_tsR14EntryState=m_tsR14Config.initialState;
    m_tsR14Active=tu.mtsIdx[component]==MtsType::SKIP &&
                 !tu.cu->slice->m_tsResidualCodingDisabledFlag && bdpcm==BdpcmMode::NONE;
  }
  if ((TsFixedPrediction::r9(TsFixedPrediction::mode()) || TsFixedPrediction::r10(TsFixedPrediction::mode()) ||
       TsFixedPrediction::r11(TsFixedPrediction::mode()) || TsFixedPrediction::r12(TsFixedPrediction::mode()) ||
       (TsFixedPrediction::r11StatsEnabled() && TsFixedPrediction::r11ObservedPolicy(TsFixedPrediction::mode()))) && tu.mtsIdx[component] == MtsType::SKIP)
  {
    m_tsScanIndex.resize(m_maxNumCoeff);
    for (int s=0;s<int(m_maxNumCoeff);++s) { m_tsScanIndex[blockPos(s)]=s; }
  }
#endif
  if (TU::getDelayedSignCoding(tu, component))
  {
    m_signPredArea = TU::getSignPredArea(tu, component);
  }

  // LOGTODO
  unsigned log2sizeX = m_log2BlockWidth;
  unsigned log2sizeY = m_log2BlockHeight;
  if (m_chType == ChannelType::CHROMA)
  {
    const_cast<int &>(m_lastShiftX) = Clip3(0, 2, int(m_width >> 3));
    const_cast<int &>(m_lastShiftY) = Clip3(0, 2, int(m_height >> 3));
  }
  else
  {
    const_cast<int &>(m_lastOffsetX) = prefixCtx[log2sizeX];
    const_cast<int &>(m_lastOffsetY) = prefixCtx[log2sizeY];

    const_cast<int &>(m_lastShiftX) = (log2sizeX + 1) >> 2;
    const_cast<int &>(m_lastShiftY) = (log2sizeY + 1) >> 2;
  }

  m_cctxBaseLevel = 4;   // default value for RRC rice derivation in VVCv1, is updated for extended RRC rice derivation
  m_histValue  = 0;   // default value for RRC rice derivation in VVCv1, is updated for history-based extention of RRC
                     // rice derivation
  m_updateHist = 0;   // default value for RRC rice derivation (history update is disabled), is updated for
                      // history-based extention of RRC rice derivation

  if (tu.cs->sps->m_spsRangeExtension.m_rrcRiceExtensionEnableFlag)
  {
    deriveRiceRRC = &CoeffCodingContext::deriveRiceExt;
  }
  else
  {
    deriveRiceRRC = &CoeffCodingContext::deriveRice;
  }
}

#if JVET_BJUT_TS_FIXED_PREDICTOR
void CoeffCodingContext::r9SupportTS(int scanPos,const TCoeff *coeff,int (&a)[5],int (&positions)[5]) const
{
  CHECK(m_tsScanIndex.empty(),"R9 inverse scan is unavailable");
  const int pos=blockPos(scanPos),x=pos%m_width,y=pos/m_width;
  const int dx[]={-1,0,-1,-2,0},dy[]={0,-1,-1,0,-2};
  for(int j=0;j<5;++j)
  {
    a[j]=0; positions[j]=-1;
    if(x+dx[j]<0 || y+dy[j]<0) { continue; }
    const int index=pos+dx[j]+dy[j]*int(m_width);
    positions[j]=m_tsScanIndex[index];
    CHECK(positions[j]>=scanPos,"Noncausal R9 native-scan access");
    a[j]=std::abs(int(coeff[index]));
  }
}

TsFixedPrediction::R9Decision CoeffCodingContext::r9PredictionTS(int publicMode,int scanPos,const TCoeff *coeff) const
{
  using namespace TsFixedPrediction;
  int a[5],positions[5]; r9SupportTS(scanPos,coeff,a,positions);
  const auto cost=[&](int v) { return tsRateTable((a[0]!=0)+(a[1]!=0)).cost(v,m_tsRice,m_maxLog2TrDynamicRange); };
  auto d=r9Decision(publicMode,a,1<<m_maxLog2TrDynamicRange,cost);
  if(publicMode!=9 && publicMode!=10) { return d; }
  const auto current=tsLocalExperts(0,scanPos,a);
  d.experts=1+(current[1]!=current[0])+(current[2]!=current[0] && current[2]!=current[1]);
  if(d.experts==1) { return d; }
  for(int t=0;t<5;++t)
  {
    const int j=positions[t];
    if(!a[t] || j<0 || (j>>m_log2CGSize)!=(scanPos>>m_log2CGSize)) { continue; }
    CHECK(j>=scanPos,"R9 validation target is not historical");
    int h[5],older[5]; r9SupportTS(j,coeff,h,older);
    const auto past=tsLocalExperts(0,j,h); // Prediction completed BEFORE scoring known a_j.
    const auto &table=tsRateTable((h[0]!=0)+(h[1]!=0));
    ++d.validation;
    for(int e=0;e<3;++e)
    {
      const int v=remap(a[t],past[e]);
      d.validationLoss[e]+=publicMode==9 ? int64_t(syntaxCost(v,m_tsRice,m_maxLog2TrDynamicRange))<<SCALE_BITS :
        table.cost(v,m_tsRice,m_maxLog2TrDynamicRange);
    }
  }
  for(int e=1;e<3;++e) { if(d.validationLoss[e]<d.validationLoss[d.expert]) { d.expert=e; } }
  d.action=current[d.expert]; d.score=r9Objective(d.action,a,cost,2);
  return d;
}

TsFixedPrediction::R10Actions CoeffCodingContext::tsLocalExperts(int mode,int scanPos,const int (&h)[5]) const
{
  using namespace TsFixedPrediction;
  const auto compute=[&]() {
    const auto cf=[&](int v) { return tsRateTable((h[0]!=0)+(h[1]!=0)).cost(v,m_tsRice,m_maxLog2TrDynamicRange); };
    const auto ci=[&](int v) { return int64_t(syntaxCost(v,m_tsRice,m_maxLog2TrDynamicRange))<<SCALE_BITS; };
    return r10Experts(mode,h,1<<m_maxLog2TrDynamicRange,cf,ci);
  };
  if(!r10CacheEnabled()) { return compute(); }
  CHECK(scanPos<m_minSubPos || scanPos>m_maxSubPos,"Expert cache target outside current CG");
  m_tsExpertCache.resize(m_maxSubPos-m_minSubPos+1); // Actual geometry, not 16.
  auto &entry=m_tsExpertCache[scanPos-m_minSubPos];
  if(entry.pool!=mode || !std::equal(h,h+5,entry.support.begin()))
  {
    entry.actions=compute(); entry.pool=mode; std::copy_n(h,5,entry.support.begin());
  }
  return entry.actions;
}

TsFixedPrediction::R10Decision CoeffCodingContext::r10PredictionTS(int mode,int scanPos,const TCoeff *coeff) const
{
  using namespace TsFixedPrediction;
  CHECK(mode<0 || mode>7,"Invalid R10 local selector"); // 0 = exact R9-9 reference.
  int h[5],positions[5]; r9SupportTS(scanPos,coeff,h,positions);
  R10Decision d; d.count=mode==6?4:3; d.actions=tsLocalExperts(mode,scanPos,h);
  d.direct=(h[0]!=0)+(h[1]!=0);
  for(int v:h) { d.n+=v!=0; d.n1+=v==1; }
  for(int e=1;e<d.count;++e)
  {
    bool unique=true; for(int k=0;k<e;++k) { unique &= d.actions[e]!=d.actions[k]; }
    d.distinct+=unique;
  }
  // Unlike legacy diagnostics, measure actual V even if current actions agree.
  // The decision still returns A in that case. These inputs remain causal.
  int64_t ci[5][4]{},cf[5][4]{}; int weights[5]{},classes[5]{},mapped[5][4]{};
  for(int t=0;t<5;++t)
  {
    const int j=positions[t];
    if(!h[t] || j<0 || (j>>m_log2CGSize)!=(scanPos>>m_log2CGSize)) { continue; }
    int older[5],pos[5]; r9SupportTS(j,coeff,older,pos);
    const auto actions=tsLocalExperts(mode,j,older); // Never reads a_j to predict j.
    const int row=d.validation++;
    weights[row]=mode==4 && r10State(older)==r10State(h)?2:1;
    classes[row]=(older[0]!=0)+(older[1]!=0);
    bool different=false;
    for(int e=0;e<d.count;++e)
    {
      mapped[row][e]=remap(h[t],actions[e]);
      ci[row][e]=int64_t(syntaxCost(mapped[row][e],m_tsRice,m_maxLog2TrDynamicRange))<<SCALE_BITS;
      different |= mapped[row][e]!=mapped[row][0];
    }
    d.effective+=different;
  }
  if(mode==3 || mode==7)
  {
    int64_t sums[4]{};
    for(int e=0;e<d.count;++e) for(int j=0;j<d.validation;++j) { sums[e]+=ci[j][e]; }
    const auto best=*std::min_element(sums,sums+d.count);
    if(std::count(sums,sums+d.count,best)>1)
      for(int e=0;e<d.count;++e) if(sums[e]==best)
        for(int j=0;j<d.validation;++j) { cf[j][e]=tsRateTable(classes[j]).cost(mapped[j][e],m_tsRice,m_maxLog2TrDynamicRange); }
  }
  r10Select(mode,d,ci,cf,weights);
  return d;
}

TsFixedPrediction::R11Targets CoeffCodingContext::r11TargetsTS(int scope,int scanPos,const TCoeff *coeff) const
{
  CHECK(m_tsScanIndex.empty(),"R11 inverse native scan unavailable");
  return TsFixedPrediction::r11Targets(scope,scanPos,m_width,m_height,m_log2CGSize,
    [&](int s){return blockPos(s);},[&](int p){return m_tsScanIndex[p];},
    [&](int s){return std::abs(int(coeff[blockPos(s)]));});
}
TsFixedPrediction::R11Decision CoeffCodingContext::r11PredictionTS(int mode,int scanPos,const TCoeff *coeff) const
{
  using namespace TsFixedPrediction;
  CHECK(mode<0 || mode>8,"Invalid R11 mode"); // 0: exact R10-3 selector reference, no public algorithm.
  const auto experts=[&](const int (&h)[5]) {
    const auto cf=[&](int v){return tsRateTable((h[0]!=0)+(h[1]!=0)).cost(v,m_tsRice,m_maxLog2TrDynamicRange);};
    const auto ci=[&](int v){return int64_t(syntaxCost(v,m_tsRice,m_maxLog2TrDynamicRange))<<SCALE_BITS;};
    return r11Experts(mode,h,1<<m_maxLog2TrDynamicRange,cf,ci); // No current-CG-only cache.
  };
  int h[5],positions[5]; r9SupportTS(scanPos,coeff,h,positions);
  R11Decision d; d.count=r11ExpertCount(mode); d.actions=experts(h);
  d.direct=(h[0]!=0)+(h[1]!=0);
  for(int v:h) { d.n+=v!=0; d.n1+=v==1; }
  for(int e=1;e<d.count;++e)
  {
    bool unique=true; for(int k=0;k<e;++k) { unique &= d.actions[e]!=d.actions[k]; }
    d.distinct+=unique;
  }
  d.targets=r11TargetsTS(r11Scope(mode),scanPos,coeff);
  R11Loss ci{},cf{}; int mapped[8][4]{},classes[8]{}; int64_t sums[4]{};
  for(int row=0;row<d.targets.count;++row)
  {
    const int j=d.targets.scan[row];
    int older[5],pos[5]; r9SupportTS(j,coeff,older,pos);
    const auto past=experts(older); // Historical experts always use their OWN class.
    classes[row]=r11Query(mode)?d.direct:(older[0]!=0)+(older[1]!=0);
    const int a=std::abs(int(coeff[blockPos(j)])); bool different=false;
    for(int e=0;e<d.count;++e)
    {
      mapped[row][e]=remap(a,past[e]);
      ci[row][e]=int64_t(syntaxCost(mapped[row][e],m_tsRice,m_maxLog2TrDynamicRange))<<SCALE_BITS;
      sums[e]+=ci[row][e]; different |= mapped[row][e]!=mapped[row][0];
    }
    d.effective+=different;
  }
  const auto best=*std::min_element(sums,sums+d.count);
  if(std::count(sums,sums+d.count,best)>1)
    for(int e=0;e<d.count;++e) if(sums[e]==best)
      for(int j=0;j<d.targets.count;++j)
        cf[j][e]=tsRateTable(classes[j]).cost(mapped[j][e],m_tsRice,m_maxLog2TrDynamicRange);
  r11Select(mode,d,ci,cf);
  return d;
}

TsFixedPrediction::MagnitudeAction CoeffCodingContext::r12ActionTS(int mode,int scanPos,const TCoeff *coeff) const
{
#if !JVET_BJUT_TS_R12_EXACT_OPT
  return r12PredictionTS(mode,scanPos,coeff).action();
#else
  using namespace TsFixedPrediction;
  CHECK(mode<0 || mode>12,"Invalid R12 action mode");
  const auto ci=[&](int v){return int64_t(syntaxCost(v,m_tsRice,m_maxLog2TrDynamicRange))<<SCALE_BITS;};
  const auto experts=[&](const int (&h)[5]) {
    const auto &table=tsRateTable((h[0]!=0)+(h[1]!=0));
    const auto cf=[&](int v){return table.cost(v,m_tsRice,m_maxLog2TrDynamicRange);};
    return r12FastExperts(mode,h,1<<m_maxLog2TrDynamicRange,cf,ci);
  };
  int h[5],positions[5]; r9SupportTS(scanPos,coeff,h,positions);
  const auto actions=experts(h); const int count=mode==3?4:3;
  bool identical=true;
  for(int e=1;e<count;++e) { identical &= actions[e]==actions[0]; }
  // Only the action is observable here. Diagnostic history is computed in
  // r12PredictionTS separately. Mode3 must include D, not only original ABC.
  if(identical) { return actions[0]; }
  R12Loss losses{};
  int slots[5]{},classes[5]{},mapped[5][4]{},rows=0; bool informative[5]{};
  for(int t=0;t<5;++t)
  {
    const int j=positions[t];
    if(j<0 || j>=scanPos || (j>>m_log2CGSize)!=(scanPos>>m_log2CGSize) || !h[t]) { continue; }
    int older[5],pos[5]; r9SupportTS(j,coeff,older,pos);
    const auto past=experts(older);
    slots[rows]=t; classes[rows]=(older[0]!=0)+(older[1]!=0);
    for(int e=0;e<count;++e)
    {
      mapped[rows][e]=remap(h[t],past[e]);
      int previous=0;
      while(previous<e && mapped[rows][previous]!=mapped[rows][e]) { ++previous; }
      losses[rows][e]=previous<e ? losses[rows][previous] : ci(mapped[rows][e]);
      if(e<3) { informative[rows] |= mapped[rows][e]!=mapped[rows][0]; }
    }
    ++rows;
  }
  const auto cfSum=[&](int e) {
    int64_t sum=0;
    for(int j=0;j<rows;++j)
    {
      const auto loss=tsRateTable(classes[j]).cost(mapped[j][e],m_tsRice,m_maxLog2TrDynamicRange);
      sum+=loss*((mode==9 || mode==10 || mode==12)?R12_WEIGHTS[slots[j]]:1);
    }
    return sum;
  };
  return actions[r12FastSelect(mode,rows,losses,slots,informative,cfSum)];
#endif
}

TsFixedPrediction::R12Decision CoeffCodingContext::r12PredictionTS(int mode,int scanPos,const TCoeff *coeff) const
{
  using namespace TsFixedPrediction;
  CHECK(mode<0 || mode>12,"Invalid R12 local mode");
  const auto ci=[&](int v){return int64_t(syntaxCost(v,m_tsRice,m_maxLog2TrDynamicRange))<<SCALE_BITS;};
  const auto experts=[&](const int (&h)[5],R12Inner *inner=nullptr) {
    const auto cf=[&](int v){return tsRateTable((h[0]!=0)+(h[1]!=0)).cost(v,m_tsRice,m_maxLog2TrDynamicRange);};
    return r12Experts(mode,h,1<<m_maxLog2TrDynamicRange,cf,ci,inner);
  };
  int h[5],positions[5]; r9SupportTS(scanPos,coeff,h,positions);
  R12Decision d; d.count=mode==3?4:3; d.actions=experts(h,&d.inner);
  std::copy_n(h,5,d.support.begin());
  d.direct=(h[0]!=0)+(h[1]!=0);
  for(int v:h) { d.n+=v!=0; d.n1+=v==1; }
  for(int t=0;t<5;++t)
  {
    const int j=positions[t];
    if(j<0 || j>=scanPos || (j>>m_log2CGSize)!=(scanPos>>m_log2CGSize) || !h[t]) { continue; }
    int older[5],pos[5]; r9SupportTS(j,coeff,older,pos);
    const auto past=experts(older); // h_j, never the target a_j nor query classification.
    const auto &table=tsRateTable((older[0]!=0)+(older[1]!=0));
    const int row=d.validation++; d.slots[row]=t; d.scan[row]=j;
    for(int e=0;e<d.count;++e)
    {
      const int mapped=remap(h[t],past[e]);
      d.ciRows[row][e]=ci(mapped); d.cfRows[row][e]=table.cost(mapped,m_tsRice,m_maxLog2TrDynamicRange);
      // LOO only concerns the original ABC experts. D cannot manufacture evidence.
      if(e<3) { d.informative[row] |= mapped!=remap(h[t],past[0]); }
    }
  }
  r12Select(mode,d);
  return d;
}

void CoeffCodingContext::finishTsR9CG(const TCoeff *coeff,bool trace,bool verifyBudget,bool report)
{
  using namespace TsFixedPrediction;
  static const bool enabled=std::getenv("TS_R9_STATS") && std::strcmp(std::getenv("TS_R9_STATS"),"0");
  static const bool tracing=std::getenv("TS_R9_TRACE") && std::strcmp(std::getenv("TS_R9_TRACE"),"0");
  const bool collect=report && enabled,debug=trace && tracing;
  if(!collect && !debug) { return; }
  struct NullSink
  {
    void encodeBin(unsigned,unsigned) {}
    void encodeBinEP(unsigned) {}
    void encodeRemAbsEP(unsigned,unsigned,unsigned,unsigned) {}
  } sink;
  auto copy=*this;
  const auto path=replayRateCG(copy,coeff,[&](int s){return rateAction(copy,s,coeff);},m_tsHistoryBins,m_tsRice,sink);
  if(verifyBudget) { CHECK(m_tsHistoryBins!=remRegBins,"R9 replay budget mismatch"); }
  const int m=r9PublicMode(mode());
  const auto key=[&](int n,int n1,int direct,int cutoff,int bucket,int current,int repeats,int validation,int experts,int expert)->R9Stats::Key {
    return {m,int(m_compID),int(m_width),int(m_height),m_tsQp,int(m_tsIntra),int(m_bdpcm),lastSubSet()+1,m_subSetId,n,n1,direct,cutoff,bucket,current,repeats,validation,experts,expert};
  };
  std::array<int64_t,R9Stats::COUNT> census{};
  census[R9Stats::TU]=m_subSetId==0; census[R9Stats::CG]=1;
  if(collect) { r9Stats().add(key(-1,-1,-1,-1,-1,-1,-1,-1,-1,-1),census); }
  uint64_t hash=1469598103934665603ULL;
  for(int s=m_minSubPos;s<=m_maxSubPos;++s)
  {
    const int a=std::abs(int(coeff[blockPos(s)])),cutoff=s<=path.pass2?10:s<=path.pass1?2:0;
    std::array<int64_t,R9Stats::COUNT> v{};
    v[R9Stats::COEFF]=1; v[R9Stats::NZ]=a!=0;
    hash=(hash^uint64_t(int64_t(coeff[blockPos(s)])))*1099511628211ULL;
    int n=-1,n1=-1,direct=-1,current=-1,repeats=-1,validation=-1,experts=-1,expert=-1;
    if(m_bdpcm==BdpcmMode::NONE && path.pass1>=0)
    {
      const auto d=r9PredictionTS(m,s,coeff); n=d.n; n1=d.n1;
      int h[5],pos[5]; r9SupportTS(s,coeff,h,pos); direct=(h[0]!=0)+(h[1]!=0);
      current=std::max(h[0],h[1]); repeats=0;
      for(int value:h) { repeats+=current>0 && value==current; }
      hash=(hash^uint64_t(2*d.action.predictor+d.action.protect))*1099511628211ULL;
      if(cutoff)
      {
        const auto mod=remap(a,d.action),base=remap(a,d.base);
        v[R9Stats::REGULAR]=1; v[R9Stats::REGULAR_NZ]=a!=0;
        v[R9Stats::AXIS]=d.axis; v[R9Stats::AXIS_COST]=d.axisCost;
        v[R9Stats::ACTION_CHANGED]=d.action!=d.base; v[R9Stats::MAP_CHANGED]=mod!=base;
        v[R9Stats::K1]=d.action.protect==1 && d.action.predictor>=3;
        if(m==9 || m==10)
        {
          validation=d.validation; experts=d.experts; expert=d.expert;
          v[R9Stats::EXPERT_A+d.expert]=1;
          const auto best=*std::min_element(d.validationLoss,d.validationLoss+3);
          for(int e=0;e<3;++e)
          {
            v[R9Stats::LOSS_A+e]=d.validationLoss[e];
            v[R9Stats::REGRET_A+e]=d.validationLoss[e]-best;
          }
          v[R9Stats::REGRET_SELECTED]=d.validationLoss[d.expert]-best;
        }
        v[R9Stats::VALIDATION]=d.validation; v[R9Stats::EXPERTS]=d.experts;
        v[R9Stats::SCORE_GAIN]=d.baseScore-d.score;
        v[R9Stats::TARGET_GAIN]=tsRateTable(direct).cost(base,m_tsRice,m_maxLog2TrDynamicRange,cutoff)-
                                tsRateTable(direct).cost(mod,m_tsRice,m_maxLog2TrDynamicRange,cutoff);
      }
    }
    if(collect) { r9Stats().add(key(n,n1,direct,cutoff,a<=2?a:a<=9?3:4,current,repeats,validation,experts,expert),v); }
  }
  if(debug) { std::fprintf(stderr,"TS_R9_TRACE mode=%d c=%d w=%u h=%u qp=%d cg=%d bins=%d hash=%llu\n",m,int(m_compID),m_width,m_height,m_tsQp,m_subSetId,m_tsHistoryBins,(unsigned long long)hash); }
}

void CoeffCodingContext::finishTsR10CG(const TCoeff *coeff,bool trace,bool verifyBudget,bool report)
{
  using namespace TsFixedPrediction;
  static const bool enabled=std::getenv("TS_R10_STATS") && !std::strcmp(std::getenv("TS_R10_STATS"),"1");
  static const bool tracing=std::getenv("TS_R10_TRACE") && !std::strcmp(std::getenv("TS_R10_TRACE"),"1");
  const bool collect=report && enabled,debug=trace && tracing;
  if(!collect && !debug) { return; }
  struct NullSink { void encodeBin(unsigned,unsigned) {} void encodeBinEP(unsigned) {}
    void encodeRemAbsEP(unsigned,unsigned,unsigned,unsigned) {} } sink;
  auto copy=*this;
  const auto path=replayRateCG(copy,coeff,[&](int s){return rateAction(copy,s,coeff);},m_tsHistoryBins,m_tsRice,sink);
  if(verifyBudget) { CHECK(m_tsHistoryBins!=remRegBins,"R10 replay budget mismatch"); }
  R10Stats::Key key; key.fill(-1);
  key[0]=r10PublicMode(mode()); key[1]=int(m_compID); key[2]=m_width; key[3]=m_height; key[4]=m_tsQp;
  key[5]=m_tsIntra; key[6]=int(m_bdpcm); key[7]=lastSubSet()+1; key[8]=m_subSetId;
  std::array<int64_t,R10Stats::COUNT> census{};
  census[R10Stats::TU]=m_subSetId==0; census[R10Stats::CG]=1;
  if(collect) { r10Stats().add(key,census); }
  uint64_t hash=1469598103934665603ULL;
  for(int s=m_minSubPos;s<=m_maxSubPos;++s)
  {
    const int a=std::abs(int(coeff[blockPos(s)])),cutoff=s<=path.pass2?10:s<=path.pass1?2:0;
    std::array<int64_t,R10Stats::COUNT> v{};
    std::fill(key.begin()+9,key.end(),-1); key[12]=cutoff;
    v[R10Stats::COEFF]=1; v[R10Stats::NZ]=a!=0;
    hash=(hash^uint64_t(int64_t(coeff[blockPos(s)])))*1099511628211ULL;
    if(m_bdpcm==BdpcmMode::NONE && cutoff)
    {
      const auto d=r10PredictionTS(key[0],s,coeff);
      hash=(hash^uint64_t(2*d.action().predictor+d.action().protect))*1099511628211ULL;
      if(collect)
      {
        key[9]=d.n; key[10]=d.n1; key[11]=d.direct; key[13]=d.validation;
        key[14]=d.effective; key[15]=d.distinct; key[16]=d.expert;
        const auto &table=tsRateTable(d.direct);
        int64_t ci[4]{},cf[4]{}; int bestI=0,bestF=0;
        for(int e=0;e<d.count;++e)
        {
          const int mapped=remap(a,d.actions[e]);
          ci[e]=int64_t(syntaxCost(mapped,m_tsRice,m_maxLog2TrDynamicRange))<<SCALE_BITS;
          cf[e]=table.cost(mapped,m_tsRice,m_maxLog2TrDynamicRange);
          v[R10Stats::CI_A+e]=ci[e]; v[R10Stats::CF_A+e]=cf[e];
          v[R10Stats::PATH_A+e]=table.cost(mapped,m_tsRice,m_maxLog2TrDynamicRange,cutoff);
          if(ci[e]<ci[bestI]) { bestI=e; } if(cf[e]<cf[bestF]) { bestF=e; }
        }
        key[17]=bestI; key[18]=bestF;
        for(int e=0;e<d.count;++e)
        { v[R10Stats::REGRET_CI_A+e]=ci[e]-ci[bestI]; v[R10Stats::REGRET_CF_A+e]=cf[e]-cf[bestF]; }
        v[R10Stats::SELECT_CI]=ci[d.expert]; v[R10Stats::SELECT_CF]=cf[d.expert];
        v[R10Stats::SELECT_REGRET_CI]=ci[d.expert]-ci[bestI]; v[R10Stats::SELECT_REGRET_CF]=cf[d.expert]-cf[bestF];
        v[R10Stats::REGULAR]=1; v[R10Stats::REGULAR_NZ]=a!=0;
        v[R10Stats::TIE]=d.ciTies>1; v[R10Stats::GUARD_REJECT]=d.guardRejected;
        const auto base=r9PredictionTS(9,s,coeff).action;
        v[R10Stats::ACTION_BASE]=d.action()!=base;
        v[R10Stats::MAP_BASE]=remap(a,d.action())!=remap(a,base);
        v[R10Stats::MAP_A]=remap(a,d.action())!=remap(a,d.actions[0]);
        v[R10Stats::K1]=d.action().protect==1 && d.action().predictor>=3;
      }
    }
    if(collect) { r10Stats().add(key,v); }
  }
  if(debug) { std::fprintf(stderr,"TS_R10_TRACE mode=%d c=%d w=%u h=%u qp=%d cg=%d bins=%d hash=%llu\n",key[0],int(m_compID),m_width,m_height,m_tsQp,m_subSetId,m_tsHistoryBins,(unsigned long long)hash); }
}

void CoeffCodingContext::finishTsR11CG(const TCoeff *coeff,bool trace,bool verifyBudget,bool report)
{
  using namespace TsFixedPrediction;
  static const bool tracing=std::getenv("TS_R11_TRACE") && !std::strcmp(std::getenv("TS_R11_TRACE"),"1");
  const bool collect=report && r11StatsEnabled() && r11ObservedPolicy(mode());
  const bool debug=trace && tracing && r11(mode());
  if(!collect && !debug) { return; }
  struct NullSink { void encodeBin(unsigned,unsigned) {} void encodeBinEP(unsigned) {}
    void encodeRemAbsEP(unsigned,unsigned,unsigned,unsigned) {} } sink;
  auto copy=*this;
  const auto path=replayRateCG(copy,coeff,[&](int s){return rateAction(copy,s,coeff);},m_tsR11HistoryBins,m_tsRice,sink);
  if(verifyBudget) { CHECK(m_tsR11HistoryBins!=remRegBins,"R11 observation replay budget mismatch"); }
  R11Stats::Key key; key.fill(-1);
  key[0]=mode(); key[2]=int(m_compID); key[3]=m_width; key[4]=m_height; key[5]=m_tsQp;
  key[6]=m_tsIntra; key[7]=int(m_bdpcm); key[8]=lastSubSet()+1; key[9]=m_subSetId;
  if(collect) for(int m=1;m<=8;++m)
  {
    key[1]=m; std::array<int64_t,R11Stats::COUNT> census{};
    census[R11Stats::TU]=m_subSetId==0; census[R11Stats::CG]=1; r11Stats().add(key,census);
  }
  uint64_t hash=1469598103934665603ULL;
  for(int s=m_minSubPos;s<=m_maxSubPos;++s)
  {
    const int a=std::abs(int(coeff[blockPos(s)])),cutoff=s<=path.pass2?10:s<=path.pass1?2:0;
    hash=(hash^uint64_t(int64_t(coeff[blockPos(s)])))*1099511628211ULL;
    if(debug && m_bdpcm==BdpcmMode::NONE && cutoff)
    {
      const auto d=r11PredictionTS(r11PublicMode(mode()),s,coeff);
      hash=(hash^uint64_t(d.action().predictor))*1099511628211ULL;
      hash=(hash^uint64_t(d.expert+4*d.effective))*1099511628211ULL;
      for(int j=0;j<d.targets.count;++j) { hash=(hash^uint64_t(d.targets.scan[j]))*1099511628211ULL; }
    }
    if(!collect) { continue; }
    const bool regular=m_bdpcm==BdpcmMode::NONE && cutoff;
    const auto full=regular?r11TargetsTS(2,s,coeff):R11Targets{};
    const auto base=regular?r10PredictionTS(3,s,coeff).action():MagnitudeAction{0,0};
    for(int m=1;m<=8;++m)
    {
      key[1]=m; std::fill(key.begin()+10,key.end(),-1); key[13]=cutoff;
      std::array<int64_t,R11Stats::COUNT> v{};
      v[R11Stats::COEFF]=1; v[R11Stats::NZ]=a!=0;
      if(regular)
      {
        const auto d=r11PredictionTS(m,s,coeff);
        key[10]=d.n; key[11]=d.n1; key[12]=d.direct;
        key[14]=full.base; key[15]=full.same; key[16]=full.count;
        key[17]=d.targets.count; key[18]=d.effective; key[19]=d.distinct; key[20]=d.expert;
        const auto &table=tsRateTable(d.direct);
        int64_t ci[4]{},cf[4]{},actualPath[4]{}; int bestI=0,bestF=0,bestP=0;
        for(int e=0;e<d.count;++e)
        {
          const int mapped=remap(a,d.actions[e]);
          ci[e]=int64_t(syntaxCost(mapped,m_tsRice,m_maxLog2TrDynamicRange))<<SCALE_BITS;
          cf[e]=table.cost(mapped,m_tsRice,m_maxLog2TrDynamicRange);
          actualPath[e]=table.cost(mapped,m_tsRice,m_maxLog2TrDynamicRange,cutoff);
          v[R11Stats::CI_A+e]=ci[e]; v[R11Stats::CF_A+e]=cf[e]; v[R11Stats::PATH_A+e]=actualPath[e];
          if(ci[e]<ci[bestI]) { bestI=e; } if(cf[e]<cf[bestF]) { bestF=e; }
          if(actualPath[e]<actualPath[bestP]) { bestP=e; }
        }
        key[21]=bestI; key[22]=bestF; key[23]=bestP;
        for(int e=0;e<d.count;++e)
        {
          v[R11Stats::REGRET_CI_A+e]=ci[e]-ci[bestI]; v[R11Stats::REGRET_CF_A+e]=cf[e]-cf[bestF];
          v[R11Stats::REGRET_PATH_A+e]=actualPath[e]-actualPath[bestP];
        }
        v[R11Stats::SELECT_CI]=ci[d.expert]; v[R11Stats::SELECT_CF]=cf[d.expert]; v[R11Stats::SELECT_PATH]=actualPath[d.expert];
        v[R11Stats::SELECT_REGRET_CI]=ci[d.expert]-ci[bestI]; v[R11Stats::SELECT_REGRET_CF]=cf[d.expert]-cf[bestF];
        v[R11Stats::SELECT_REGRET_PATH]=actualPath[d.expert]-actualPath[bestP];
        v[R11Stats::REGULAR]=1; v[R11Stats::REGULAR_NZ]=a!=0;
        v[R11Stats::CI_UNIQUE]=d.ciTies==1; v[R11Stats::CI_TIE]=d.ciTies>1;
        v[R11Stats::NO_EVIDENCE]=d.effective==0; v[R11Stats::EMPTY]=d.targets.count==0;
        v[R11Stats::DEFAULT_A]=d.distinct>1 && !d.effective && !d.fallback;
        v[R11Stats::DEFAULT_C]=d.fallback; v[R11Stats::SELECT_D]=d.expert==3;
        v[R11Stats::ACTION_BASE]=d.action()!=base; v[R11Stats::MAP_BASE]=remap(a,d.action())!=remap(a,base);
        v[R11Stats::SAME_ADDED]=d.targets.same-d.targets.base;
        v[R11Stats::CROSS_ADDED]=d.targets.count-d.targets.same;
      }
      r11Stats().add(key,v);
    }
  }
  if(debug) { std::fprintf(stderr,"TS_R11_TRACE mode=%d c=%d w=%u h=%u qp=%d cg=%d bins=%d hash=%llu\n",r11PublicMode(mode()),int(m_compID),m_width,m_height,m_tsQp,m_subSetId,m_tsR11HistoryBins,(unsigned long long)hash); }
}

void CoeffCodingContext::finishTsR12CG(const TCoeff *coeff,bool trace,bool verifyBudget,bool report)
{
  using namespace TsFixedPrediction;
  const auto &options=r12Observation();
  const bool collect=report && options.stats,debug=trace && options.trace;
  if(!collect && !debug) { return; }
  struct NullSink { void encodeBin(unsigned,unsigned) {} void encodeBinEP(unsigned) {}
    void encodeRemAbsEP(unsigned,unsigned,unsigned,unsigned) {} } sink;
  auto copy=*this;
  const auto path=replayRateCG(copy,coeff,[&](int s){return rateAction(copy,s,coeff);},m_tsR12HistoryBins,m_tsRice,sink);
  if(verifyBudget) { CHECK(m_tsR12HistoryBins!=remRegBins,"R12 observation replay budget mismatch"); }
  R12Stats::Key key{{mode(),0,int(m_compID),int(m_width),int(m_height),m_tsQp,int(m_tsIntra),int(m_bdpcm),-1,-1}};
  if(collect) for(int k=0;k<options.count;++k)
  {
    key[1]=options.modes[k]; std::array<int64_t,R12Stats::COUNT> v{};
    v[R12Stats::TU]=m_subSetId==0; v[R12Stats::CG]=1; r12Stats().add(key,v);
  }
  uint64_t hash=1469598103934665603ULL;
  for(int s=m_minSubPos;s<=m_maxSubPos;++s)
  {
    const int a=std::abs(int(coeff[blockPos(s)])),cutoff=s<=path.pass2?10:s<=path.pass1?2:0;
    const bool regular=m_bdpcm==BdpcmMode::NONE && cutoff;
    hash=(hash^uint64_t(int64_t(coeff[blockPos(s)])))*1099511628211ULL;
    if(debug && regular)
    {
      const auto d=r12PredictionTS(r12(mode())?r12PublicMode(mode()):0,s,coeff);
      hash=(hash^uint64_t(d.action().predictor))*1099511628211ULL;
      hash=(hash^uint64_t(d.expert+4*d.effective))*1099511628211ULL;
      for(int j=0;j<d.validation;++j) { hash=(hash^uint64_t(d.scan[j]+32*d.slots[j]))*1099511628211ULL; }
    }
    if(!collect) { continue; }
    const auto base=regular?r10PredictionTS(3,s,coeff).action():MagnitudeAction{0,0};
    for(int k=0;k<options.count;++k)
    {
      const int m=options.modes[k]; key[1]=m; key[8]=cutoff; key[9]=-1;
      std::array<int64_t,R12Stats::COUNT> v{};
      v[R12Stats::COEFF]=1; v[R12Stats::NZ]=a!=0;
      if(regular)
      {
        const auto d=r12PredictionTS(m,s,coeff); key[9]=d.n;
        v[R12Stats::REGULAR]=1; v[R12Stats::EMPTY]=!d.validation; v[R12Stats::EFFECTIVE]=d.effective;
        v[R12Stats::CI_TIE]=d.ciTies>1; v[R12Stats::CI_UNIQUE]=d.ciTies==1;
        v[R12Stats::GAP_Q]=d.ciTies==1 && d.ciGap<=R12_Q;
        v[R12Stats::GAP_GT_Q]=d.ciTies==1 && d.ciGap>R12_Q;
        v[R12Stats::NEAR]=d.nearMask!=0; v[R12Stats::LEGAL_LOO]=d.legalDeletes;
        v[R12Stats::DIRECT_UNIQUE]=d.directWinner>=0; v[R12Stats::EXPERT_A+d.expert]=1;
        v[R12Stats::ACTION_BASE]=d.action()!=base; v[R12Stats::MAP_BASE]=remap(a,d.action())!=remap(a,base);
        v[R12Stats::CI_GAP]=d.ciGap; v[R12Stats::VALIDATION]=d.validation;
        for(int j=0;j<d.validation;++j) { ++v[R12Stats::VL+d.slots[j]]; }
        if(r12WeightedC(m))
        {
          const auto &i=d.inner; v[R12Stats::INNER]=1;
          v[R12Stats::RAW_CHANGED]=i.raw!=i.oldRaw; v[R12Stats::C_CHANGED]=i.predictor(m)!=i.oldC;
          v[R12Stats::G_OLD]=i.oldGain; v[R12Stats::G_WEIGHTED]=i.gain;
          v[R12Stats::FULL_PENALTY]=i.full; v[R12Stats::SOFT_PENALTY]=i.soft;
          v[R12Stats::RAW_ACCEPT]=i.gain>0; v[R12Stats::FULL_ACCEPT]=i.gain>i.full;
          v[R12Stats::SOFT_ACCEPT]=i.gain>i.soft;
          for(int j=0;j<5;++j) { v[R12Stats::DELTA_L+j]=i.delta[j]; }
          if(i.maxSlot>=0) { v[R12Stats::MAX_L+i.maxSlot]=1; }
        }
        const auto &table=tsRateTable(d.direct);
        int64_t ci[4]{},cf[4]{},actualPath[4]{};
        for(int e=0;e<d.count;++e)
        {
          const int mapped=remap(a,d.actions[e]);
          ci[e]=int64_t(syntaxCost(mapped,m_tsRice,m_maxLog2TrDynamicRange))<<SCALE_BITS;
          cf[e]=table.cost(mapped,m_tsRice,m_maxLog2TrDynamicRange);
          actualPath[e]=table.cost(mapped,m_tsRice,m_maxLog2TrDynamicRange,cutoff);
          v[R12Stats::TARGET_CI_A+e]=ci[e]; v[R12Stats::TARGET_CF_A+e]=cf[e]; v[R12Stats::TARGET_PATH_A+e]=actualPath[e];
        }
        v[R12Stats::TARGET_CI_SELECTED]=ci[d.expert]; v[R12Stats::TARGET_CF_SELECTED]=cf[d.expert];
        v[R12Stats::TARGET_PATH_SELECTED]=actualPath[d.expert];
        const int mappedBase=remap(a,base);
        v[R12Stats::TARGET_CI_BASE]=int64_t(syntaxCost(mappedBase,m_tsRice,m_maxLog2TrDynamicRange))<<SCALE_BITS;
        v[R12Stats::TARGET_CF_BASE]=table.cost(mappedBase,m_tsRice,m_maxLog2TrDynamicRange);
        v[R12Stats::TARGET_PATH_BASE]=table.cost(mappedBase,m_tsRice,m_maxLog2TrDynamicRange,cutoff);
        v[R12Stats::REGRET_CI_SELECTED]=ci[d.expert]-*std::min_element(ci,ci+d.count);
        v[R12Stats::REGRET_CF_SELECTED]=cf[d.expert]-*std::min_element(cf,cf+d.count);
        v[R12Stats::REGRET_PATH_SELECTED]=actualPath[d.expert]-*std::min_element(actualPath,actualPath+d.count);
        if(options.detailLimit) { r12Stats().detail(m,s,a,cutoff,d); }
      }
      r12Stats().add(key,v);
    }
  }
  if(debug) { std::fprintf(stderr,"TS_R12_TRACE trajectory=%d c=%d w=%u h=%u qp=%d cg=%d bins=%d hash=%llu\n",mode(),int(m_compID),m_width,m_height,m_tsQp,m_subSetId,m_tsR12HistoryBins,(unsigned long long)hash); }
}

void CoeffCodingContext::observeTsR13Diagnostic(const TCoeff *coeff,const Ctx &entryContext)
{
  using namespace TsFixedPrediction;
  const auto &o=r13Observation();
  if(!o.diagnostic || m_tsPoc>o.diagnosticMaxPoc || (o.poc>=0 && o.poc!=m_tsPoc) ||
     (o.diagnosticComponent>=0 && o.diagnosticComponent!=int(m_compID))) { return; }
  constexpr int capacity=1<<MLS_CG_SIZE;
  const int count=m_maxSubPos-m_minSubPos+1;
  CHECK(count>capacity,"R13 diagnosis CG exceeds local cache");
  int h[capacity][5],p[3][capacity],a[capacity],support[capacity]{};
  int nonzero=0;
  for(int i=0;i<count;++i)
  {
    const int scan=m_minSubPos+i;
    r13SupportTS(scan,coeff,h[i]);
    a[i]=std::abs(int(coeff[blockPos(scan)])); nonzero+=a[i]!=0;
    for(int value:h[i]) { support[i]+=value!=0; }
    p[0][i]=std::max(h[i][0],h[i][1]);
    p[1][i]=r13Predict(1,h[i],m_tsRice,m_maxLog2TrDynamicRange);
    p[2][i]=r13Predict(2,h[i],m_tsRice,m_maxLog2TrDynamicRange);
  }
  int endBins[3]; int64_t rates[3]; RateReplayPath paths[3];
  for(int m=0;m<3;++m)
  {
    // A fresh deep context copy AND regular-bin budget for each branch.
    // Branch state cannot reach the real Writer or another candidate.
    Ctx context(entryContext); auto geometry=*this; endBins[m]=remRegBins;
    FractionalSink sink{static_cast<CtxStore<BinProbModel_Std>&>(context)};
    paths[m]=replayRateCG(geometry,coeff,[&](int scan) { return p[m][scan-m_minSubPos]; },endBins[m],m_tsRice,sink);
    CHECK(sink.bits>uint64_t(std::numeric_limits<int64_t>::max()),"R13 diagnostic rate exceeds signed range");
    rates[m]=int64_t(sink.bits);
  }
  auto &stats=r13Diagnostic();
  const int bucket=remRegBins<4?0:remRegBins<16?1:remRegBins<64?2:3;
  R13Diagnostic::CGKey key{{mode(),m_tsPoc,int(m_compID),int(m_width),int(m_height),m_tsQp,
                            int(m_tsIntra),int(m_bdpcm),lastSubSet()+1,bucket}};
  std::array<int64_t,R13Diagnostic::CG_FIELDS> cg{};
  cg[R13Diagnostic::CG_TU]=m_subSetId==0; cg[R13Diagnostic::CG_COUNT]=1;
  cg[R13Diagnostic::CG_CODED]=isSigGroup(); cg[R13Diagnostic::CG_COEFF]=count; cg[R13Diagnostic::CG_NZ]=nonzero;
  for(int m=0;m<3;++m)
  {
    cg[R13Diagnostic::BITS_CURRENT+m]=rates[m]; cg[R13Diagnostic::BINS_CURRENT+m]=endBins[m];
    cg[R13Diagnostic::BEST_CURRENT+m]=rates[m]==*std::min_element(rates,rates+3);
  }
  for(int reference=0;reference<2;++reference)
  {
    const int64_t delta=rates[2]-rates[reference];
    const int start=reference==0?R13Diagnostic::S_VS_C_BETTER:R13Diagnostic::S_VS_U_BETTER;
    cg[start+(delta<0?0:delta==0?1:2)]=1;
    cg[start+3]=std::max<int64_t>(0,-delta); cg[start+4]=std::max<int64_t>(0,delta);
  }
  stats.addCG(key,cg);
  for(int i=0;i<count;++i)
  {
    const int scan=m_minSubPos+i;
    const int targetBucket=a[i]<=2?a[i]:a[i]<=4?3:a[i]<=8?4:5;
    int cutoff[3],mapped[3];
    for(int m=0;m<3;++m)
    {
      cutoff[m]=scan<=paths[m].pass2?10:scan<=paths[m].pass1?2:0;
      mapped[m]=m_bdpcm==BdpcmMode::NONE && cutoff[m] ? remap(a[i],p[m][i]) : a[i];
    }
    for(int m=0;m<3;++m)
    {
      R13Diagnostic::CoeffKey ck{{mode(),m_tsPoc,int(m_compID),int(m_width),int(m_height),m_tsQp,
                                 int(m_tsIntra),int(m_bdpcm),m,cutoff[m],support[i],targetBucket}};
      std::array<int64_t,R13Diagnostic::COEFF_FIELDS> v{};
      v[R13Diagnostic::POS]=1; v[R13Diagnostic::NZ]=a[i]!=0;
      v[R13Diagnostic::REGULAR_NZ]=a[i]!=0 && m_bdpcm==BdpcmMode::NONE && cutoff[m]!=0;
      v[R13Diagnostic::P_EQ_CURRENT]=equivalentPredictors(p[m][i],p[0][i]);
      v[R13Diagnostic::P_EQ_UNIFORM]=equivalentPredictors(p[m][i],p[1][i]);
      v[R13Diagnostic::P_EQ_SPATIAL]=equivalentPredictors(p[m][i],p[2][i]);
      v[R13Diagnostic::MAP_CURRENT_DIFF]=mapped[m]!=mapped[0];
      v[R13Diagnostic::MAP_UNIFORM_DIFF]=mapped[m]!=mapped[1];
      if(a[i])
      {
        v[R13Diagnostic::HIT]=p[m][i]==a[i]; v[R13Diagnostic::UNDER]=p[m][i]<a[i]; v[R13Diagnostic::OVER]=p[m][i]>a[i];
        v[R13Diagnostic::DOWN1]=p[m][i]==a[i]-1; v[R13Diagnostic::UP1]=int64_t(p[m][i])==int64_t(a[i])+1;
        v[R13Diagnostic::ABS_ERROR]=std::abs(int64_t(p[m][i])-a[i]);
        v[R13Diagnostic::MAP_ONE]=mapped[m]==1; v[R13Diagnostic::MAP_TWO]=mapped[m]==2; v[R13Diagnostic::MAP_HIGH]=mapped[m]>2;
        // Deliberately a full-regular integer proxy on every nonzero sample;
        // these sums are NOT branch CABAC costs and do not simulate bypass.
        v[R13Diagnostic::PROXY_COST]=syntaxCost(remap(a[i],p[m][i]),m_tsRice,m_maxLog2TrDynamicRange);
        v[R13Diagnostic::PROXY_CURRENT]=syntaxCost(remap(a[i],p[0][i]),m_tsRice,m_maxLog2TrDynamicRange);
        v[R13Diagnostic::PROXY_UNIFORM]=syntaxCost(remap(a[i],p[1][i]),m_tsRice,m_maxLog2TrDynamicRange);
        v[R13Diagnostic::TARGET_MAG_SUM]=a[i]; v[R13Diagnostic::PRED_MAG_SUM]=p[m][i];
      }
      // Support attribution here is conditional on a nonzero final target,
      // matching HIT/UNDER/OVER. Zero targets retain their own population row.
      for(int j=0;j<5;++j) if(a[i] && h[i][j])
      {
        v[j<2?R13Diagnostic::NEAR_SUPPORT:R13Diagnostic::FAR_SUPPORT]++;
        if(p[m][i]>1)
        {
          v[j<2?R13Diagnostic::EXACT_NEAR:R13Diagnostic::EXACT_FAR]+=p[m][i]==h[i][j];
          v[j<2?R13Diagnostic::DOWN_NEAR:R13Diagnostic::DOWN_FAR]+=int64_t(p[m][i])+1==h[i][j];
          v[j<2?R13Diagnostic::UP_NEAR:R13Diagnostic::UP_FAR]+=int64_t(p[m][i])-1==h[i][j];
        }
      }
      stats.addCoeff(ck,v);
    }
  }
  const int64_t loss=rates[2]-rates[1];
  if(stats.wantsExample(loss))
  {
    std::ostringstream line;
    line<<"trajectory="<<mode()<<" poc="<<m_tsPoc<<" c="<<int(m_compID)<<" x="<<m_tsTuX<<" y="<<m_tsTuY
        <<" w="<<m_width<<" h="<<m_height<<" qp="<<m_tsQp<<" cg="<<m_subSetId<<" entry_bins="<<remRegBins
        <<" rate_c/u/s="<<rates[0]<<"/"<<rates[1]<<"/"<<rates[2]<<" loss_s_u_frac="<<loss<<" coeff(a/pc/pu/ps:H)=";
    for(int i=0;i<count;++i)
    {
      line<<"["<<a[i]<<"/"<<p[0][i]<<"/"<<p[1][i]<<"/"<<p[2][i]<<":";
      for(int j=0;j<5;++j) { line<<(j?",":"")<<h[i][j]; } line<<"]";
    }
    stats.example(loss,line.str());
  }
}

void CoeffCodingContext::finishTsR13CG(const TCoeff *coeff,bool trace,bool verifyBudget,bool report)
{
  using namespace TsFixedPrediction;
  const auto &options=r13Observation();
  const bool collect=report && options.stats,debug=trace && options.trace;
  if((!collect && !debug) || (options.poc>=0 && options.poc!=m_tsPoc)) { return; }
  CHECK(m_tsR13EntryBins<0,"R13 observation missing actual TS CG entry budget");
  struct NullSink { void encodeBin(unsigned,unsigned) {} void encodeBinEP(unsigned) {}
    void encodeRemAbsEP(unsigned,unsigned,unsigned,unsigned) {} } sink;
  auto copy=*this; int bins=m_tsR13EntryBins;
  const auto path=replayRateCG(copy,coeff,[&](int s){return rateAction(copy,s,coeff);},bins,m_tsRice,sink);
  if(verifyBudget) { CHECK(bins!=remRegBins,"R13 observation replay budget mismatch"); }
  R13Stats::Key key{{mode(),0,int(m_compID),int(m_width),int(m_height),m_tsQp,
                    int(m_tsIntra),int(m_bdpcm),lastSubSet()+1,-1,-1,-1}};
  if(collect) for(int m=1;m<=2;++m)
  {
    key[1]=m; std::array<int64_t,R13Stats::COUNT> v{};
    v[R13Stats::TU]=m_subSetId==0; v[R13Stats::CG]=1; r13Stats().add(key,v);
  }
  uint64_t hash=1469598103934665603ULL;
  for(int s=m_minSubPos;s<=m_maxSubPos;++s)
  {
    const int a=std::abs(int(coeff[blockPos(s)])),cutoff=s<=path.pass2?10:s<=path.pass1?2:0;
    const bool regular=m_bdpcm==BdpcmMode::NONE && cutoff;
    hash=(hash^uint64_t(int64_t(coeff[blockPos(s)])))*1099511628211ULL;
    if(debug && regular)
    {
      const auto action=rateAction(copy,s,coeff);
      hash=(hash^uint64_t(action.predictor))*1099511628211ULL;
    }
    if(!collect && !debug) { continue; }
    int h[5]; const unsigned valid=r13SupportTS(s,coeff,h);
    const auto u=r13Decision(1,h,m_tsRice,m_maxLog2TrDynamicRange);
    const auto spatial=r13Decision(2,h,m_tsRice,m_maxLog2TrDynamicRange);
    int nz[5],n=0; for(int v:h) { if(v) { nz[n++]=v; } }
    const int old=localPredict(10,std::max(h[0],h[1]),nz,n,m_tsRice,m_maxLog2TrDynamicRange);
    if(debug && report) { r13Stats().detail(m_tsPoc,int(m_compID),m_width,m_height,m_subSetId,s,a,cutoff,h,old,u,spatial); }
    if(!collect) { continue; }
    for(int m=1;m<=2;++m)
    {
      const auto &d=m==1?u:spatial;
      key[1]=m; key[9]=cutoff; key[10]=d.n; key[11]=d.weightSum;
      std::array<int64_t,R13Stats::COUNT> v{};
      v[R13Stats::COEFF]=1; v[R13Stats::NZ]=a!=0;
      v[R13Stats::REMAP_POSITION]=regular; v[R13Stats::REMAP_NZ]=regular && a!=0;
      v[R13Stats::SPARSE]=!d.scored; v[R13Stats::SCORED]=d.scored;
      const bool sameCurrent=equivalentPredictors(d.predictor,d.current);
      v[sameCurrent?R13Stats::SELECT_CURRENT:d.predictor<=1?R13Stats::SELECT_IDENTITY:R13Stats::SELECT_OTHER]=1;
      v[R13Stats::IDENTITY_ACTION]=d.predictor<=1; v[R13Stats::TIED_BEST]=d.tiedBest;
      v[R13Stats::VS_R2]=!equivalentPredictors(d.predictor,old);
      v[R13Stats::VS_PAIR]=!equivalentPredictors(u.predictor,spatial.predictor);
      v[R13Stats::MAP_VS_R2]=regular && remap(a,d.predictor)!=remap(a,old);
      v[R13Stats::MAP_VS_PAIR]=regular && remap(a,u.predictor)!=remap(a,spatial.predictor);
      if(d.scored)
      {
        v[R13Stats::BEST_SCORE_SUM]=d.bestScore;
        int64_t currentScore=0;
        for(int k=0;k<d.candidateCount;++k)
          if(equivalentPredictors(d.candidates[k],d.current)) { currentScore=d.scores[k]; }
        v[R13Stats::CURRENT_SCORE_SUM]=currentScore;
        if(d.secondScore>=0)
        {
          v[R13Stats::VALID_MARGIN]=1; v[R13Stats::MARGIN_SUM]=d.secondScore-d.bestScore;
          v[R13Stats::SECOND_SCORE_SUM]=d.secondScore;
        }
        // Compare old and new costs on the SAME sample weights. For uniform
        // this is exactly R2-2; for spatial this is a diagnostic weighted-old tie.
        int64_t oldCurrent=0;
        for(int j=0;j<5;++j) if(h[j])
          oldCurrent+=(m==2 && j<2?2:1)*syntaxCost(remap(h[j],d.current),m_tsRice,m_maxLog2TrDynamicRange);
        for(int k=0;k<d.candidateCount;++k)
        {
          int64_t oldCost=0;
          for(int j=0;j<5;++j) if(h[j])
            oldCost+=(m==2 && j<2?2:1)*syntaxCost(remap(h[j],d.candidates[k]),m_tsRice,m_maxLog2TrDynamicRange);
          if(oldCost==oldCurrent && d.scores[k]<currentScore) { v[R13Stats::CURRENT_TIE_BROKEN]=1; }
        }
      }
      v[R13Stats::HIT]=d.hit; v[R13Stats::DOWN]=d.down; v[R13Stats::UP]=d.up;
      v[R13Stats::WEIGHTED_HIT]=d.weightedHit;
      v[R13Stats::WEIGHTED_DOWN]=d.weightedDown; v[R13Stats::WEIGHTED_UP]=d.weightedUp;
      for(int j=0;j<5;++j)
      {
        v[R13Stats::UNIT_SAMPLE]+=h[j]==1; v[R13Stats::TWO_SAMPLE]+=h[j]==2;
        v[R13Stats::VALID_L+j]=(valid>>j)&1; v[R13Stats::NZ_L+j]=h[j]!=0;
      }
      r13Stats().add(key,v);
    }
  }
  if(debug) { r13Stats().trace(report,m_tsPoc,int(m_compID),m_width,m_height,m_tsQp,m_subSetId,bins,hash); }
}

void CoeffCodingContext::reportTsR14TrialCG(int trialState,bool zeroed)
{
  using namespace TsFixedPrediction;
  const auto &o=r14Observation();
  if(!o.stats || (o.poc>=0 && o.poc!=m_tsPoc)) { return; }
  r14Stats().trial({m_tsR14Config.publicMode,int(m_compID),int(m_width),int(m_height),m_tsQp,
    int(m_tsIntra),lastSubSet()+1,int(m_tsR14Active)},zeroed,trialState!=m_tsR14EntryState);
}

void CoeffCodingContext::finishTsR14CG(const TCoeff *coeff,bool trace,bool report)
{
  using namespace TsFixedPrediction;
  const auto &o=r14Observation();
  const bool collect=report && o.stats,debug=trace && o.trace;
  if((!collect && !debug) || (o.poc>=0 && o.poc!=m_tsPoc)) { return; }
  // Reconstruct only from the saved entry state and final coefficients. Never
  // commit observations into the live algorithm or mix trial statistics here.
  auto copy=*this; copy.restoreTsR14State(m_tsR14EntryState);
  R14Stats::Key key{{m_tsR14Config.publicMode,int(m_compID),int(m_width),int(m_height),m_tsQp,
    int(m_tsIntra),int(m_bdpcm),int(m_tsR14Active),lastSubSet()+1,-1,-1,-1,-1}};
  if(collect)
  {
    std::array<int64_t,R14Stats::COUNT> v{};
    v[R14Stats::TU]=m_subSetId==0; v[R14Stats::CG]=1; r14Stats().add(key,v);
  }
  uint64_t hash=1469598103934665603ULL;
  for(int scan=m_minSubPos;scan<=m_maxSubPos;++scan)
  {
    const int64_t signedLevel=coeff[blockPos(scan)];
    const int64_t wideMagnitude=signedLevel<0?-signedLevel:signedLevel;
    CHECK(wideMagnitude>std::numeric_limits<int>::max(),"R14 observation magnitude overflow");
    const int a=int(wideMagnitude),before=copy.tsR14State();
    const int cutoff=isSigGroup()?(scan<=m_tsR14Pass2?10:scan<=m_tsR14Pass1?2:0):-1;
    int h[5]; r13SupportTS(scan,coeff,h);
    R14Decision d; d.k=m_tsR14Config.k; d.r=r14Output(m_tsR14Config,before);
    d.predictor=-1; d.current=std::max(h[0],h[1]);
    for(int j=0;j<5;++j) if(h[j]) { ++d.n; if(j<2) { ++d.nearCount; } else { ++d.farCount; } }
    R14Update u; u.state=before; u.beforeR=u.afterR=u.target=d.r;
    const bool evaluated=m_tsR14Active && isSigGroup();
    if(evaluated) { d=copy.prepareTsR14(scan,coeff); u=copy.commitTsR14(d,a); }
    for(int64_t value:{signedLevel,int64_t(d.predictor),int64_t(before),int64_t(u.state),int64_t(cutoff)})
      hash=(hash^uint64_t(value))*1099511628211ULL;
    if(debug && report) { r14Stats().detail(m_tsPoc,int(m_compID),m_width,m_height,m_tsQp,m_subSetId,scan,a,cutoff,before,h,d,u); }
    if(!collect) { continue; }
    key[9]=cutoff; key[10]=d.n; key[11]=before; key[12]=d.r;
    std::array<int64_t,R14Stats::COUNT> v{};
    v[R14Stats::COEFF]=1; v[R14Stats::NZ]=a!=0; v[R14Stats::TARGET]=m_tsR14Active;
    v[R14Stats::SPARSE]=d.n<3; v[R14Stats::ZERO_EVENT]=a==0;
    v[R14Stats::MISSING_NEAR]=!d.nearCount; v[R14Stats::MISSING_FAR]=!d.farCount;
    v[R14Stats::FIXED_EVENT]=evaluated && !m_tsR14Config.dynamic;
    v[R14Stats::NEAR_SUM]=d.nearCount; v[R14Stats::FAR_SUM]=d.farCount;
    const bool pChanged=evaluated && !equivalentPredictors(d.predictor,d.current);
    v[R14Stats::P_CURRENT]=pChanged; m_tsR14ObsPChanged|=pChanged;
    v[R14Stats::REMAP_NZ]=evaluated && cutoff>0 && a!=0;
    v[R14Stats::MAP_CURRENT]=evaluated && cutoff>0 && remap(a,d.predictor)!=remap(a,d.current);
    if(evaluated)
    {
      const int initialPredictor=d.winners[r14Output(m_tsR14Config,m_tsR14Config.initialState)];
      v[R14Stats::P_INITIAL]=!equivalentPredictors(d.predictor,initialPredictor);
      v[R14Stats::MAP_INITIAL]=cutoff>0 && remap(a,d.predictor)!=remap(a,initialPredictor);
    }
    if(u.eligible)
    {
      ++m_tsR14ObsEligible;
      v[R14Stats::ELIGIBLE]=1; v[R14Stats::SAME_WINNERS]=u.sameWinners;
      v[u.direction>0?R14Stats::UP:u.direction<0?R14Stats::DOWN:R14Stats::NEUTRAL]=1;
      v[R14Stats::STATE_CHANGE]=u.state!=before;
      v[R14Stats::WEIGHT_CHANGE]=u.beforeR!=u.afterR;
      const bool phaseOnly=u.state!=before && u.beforeR==u.afterR;
      v[R14Stats::PHASE_ONLY]=phaseOnly;
      v[R14Stats::TARGET_DISTANCE]=std::abs(u.target-u.beforeR);
      if(u.beforeR!=u.afterR && m_tsR14ObsFirstWeight<0) { m_tsR14ObsFirstWeight=m_tsR14ObsEligible; }
      if(u.direction)
      {
        v[R14Stats::DIRECTION_REVERSE]=m_tsR14ObsDirection && m_tsR14ObsDirection!=u.direction;
        m_tsR14ObsDirection=u.direction;
      }
      int costs[5]; int best=INT_MAX,ties=0;
      for(int r=0;r<=d.k;++r) { costs[r]=r14FeedbackCost(a,d.winners[r],m_tsRice,m_maxLog2TrDynamicRange); best=std::min(best,costs[r]); }
      for(int r=0;r<=d.k;++r) { ties+=costs[r]==best; }
      v[R14Stats::FEEDBACK_TIE]=ties>1;
      const int gain=costs[u.beforeR]-costs[u.afterR];
      v[gain>0?R14Stats::STEP_BETTER:gain<0?R14Stats::STEP_WORSE:R14Stats::STEP_EQUAL]=1;
      if(m_tsR14ObsPair)
      {
        const int nextGain=costs[m_tsR14ObsBefore]-costs[m_tsR14ObsAfter];
        v[R14Stats::NEXT_PAIR]=1; v[R14Stats::NEXT_GAIN]=nextGain;
        v[nextGain>0?R14Stats::NEXT_POS:nextGain<0?R14Stats::NEXT_NEG:R14Stats::NEXT_ZERO]=1;
        v[R14Stats::NEXT_CROSS_CG]=m_tsR14ObsCG!=m_subSetId;
        v[R14Stats::NEXT_PHASE_PAIR]=m_tsR14ObsPhase;
        v[R14Stats::NEXT_PHASE_GAIN]=m_tsR14ObsPhase?nextGain:0;
        const int beforePredictor=d.winners[m_tsR14ObsBefore],afterPredictor=d.winners[m_tsR14ObsAfter];
        v[R14Stats::NEXT_P_CHANGED]=!equivalentPredictors(beforePredictor,afterPredictor);
        v[R14Stats::NEXT_MAP_CHANGED]=cutoff>0 && remap(a,beforePredictor)!=remap(a,afterPredictor);
        CHECK(m_tsR14ObsPhase && nextGain,"R14 phase-only next gain must be zero");
      }
      m_tsR14ObsPair=true; m_tsR14ObsPhase=phaseOnly;
      m_tsR14ObsBefore=u.beforeR; m_tsR14ObsAfter=u.afterR; m_tsR14ObsCG=m_subSetId;
    }
    r14Stats().add(key,v);
  }
  CHECK(copy.tsR14State()!=m_tsR14State,"R14 final observation state differs from actual syntax state");
  if(collect && m_subSetId==lastSubSet())
  {
    key[9]=key[10]=key[11]=key[12]=-1;
    std::array<int64_t,R14Stats::COUNT> v{};
    v[R14Stats::TU_VALID_SUM]=m_tsR14ObsEligible;
    v[m_tsR14ObsFirstWeight>=0?R14Stats::TU_WITH_WEIGHT:R14Stats::TU_NO_WEIGHT]=1;
    v[m_tsR14ObsPChanged?R14Stats::TU_WITH_PDIFF:R14Stats::TU_NO_PDIFF]=1;
    if(m_tsR14ObsFirstWeight>=0)
    {
      v[R14Stats::TU_FIRST_WEIGHT_SUM]=m_tsR14ObsFirstWeight;
      v[R14Stats::TU_REMAIN_VALID_SUM]=m_tsR14ObsEligible-m_tsR14ObsFirstWeight;
    }
    v[R14Stats::NEXT_UNPAIRED]=m_tsR14ObsPair;
    r14Stats().add(key,v);
  }
  if(debug) { r14Stats().trace(report,m_tsPoc,int(m_compID),m_width,m_height,m_tsQp,m_subSetId,remRegBins,m_tsR14EntryState,m_tsR14State,hash); }
}

void CoeffCodingContext::finishTsPredictorCG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report)
{
  using namespace TsFixedPrediction;
  const int policy = mode();
  if(r17(policy)) { return; } // First-pass bounds live only inside the current CG call.
  if(r15(policy)) { return; } // Stateless; the next CG reads its finalized q.
  if(r14(policy))
  {
    if(trace || report) { finishTsR14CG(coeff,trace,report); }
    return; // R14 has already committed once per coefficient, never per CG.
  }
  // No history is committed for R13. Shadow collection on a legacy trajectory
  // is opt-in and must not replace that trajectory's own state updates.
  if(trace || report)
  {
    const auto &o=r13Observation();
    if(o.stats || o.trace) { finishTsR13CG(coeff,trace,verifyBudget,report); }
  }
  if(r13(policy)) { return; }
#if JVET_BJUT_TS_R36_EXACT_OPT
  // R3-local/R6 have no predictor history to commit after an RDOQ CG. Their
  // original finish paths also return without work when neither observation
  // flag is requested. Do not apply this to TU-history/adaptive algorithms.
  if(!trace && !report && (r3Local(policy) || r6(policy))) { return; }
#endif
  if(r12(policy) || policy==73) { finishTsR12CG(coeff,trace,verifyBudget,report); }
  if(r12(policy)) { return; } // No persistent predictor state or old-round statistics.
  if(r11(policy) || (r11StatsEnabled() && r11ObservedPolicy(policy))) { finishTsR11CG(coeff,trace,verifyBudget,report); }
  if(r11(policy)) { return; }
  if (r10(policy)) { finishTsR10CG(coeff, trace, verifyBudget, report); return; }
  if (r9(policy)) { finishTsR9CG(coeff, trace, verifyBudget, report); return; }
  if (r8(policy)) { finishTsR8CG(coeff, trace, verifyBudget, report); return; }
  if (r6(policy)) { finishTsR6CG(coeff, trace, verifyBudget, report); return; }
  if (r5(policy)) { finishTsR5CG(coeff, trace, verifyBudget, report); return; }
  if (r4(policy)) { finishTsR4CG(coeff, trace, verifyBudget, report); return; }
  static const bool statsEnabled = std::getenv("TS_R2_STATS") && std::strcmp(std::getenv("TS_R2_STATS"), "0");
  static const bool r3StatsEnabled = std::getenv("TS_R3_STATS") && std::strcmp(std::getenv("TS_R3_STATS"), "0");
  const bool collectR2 = report && statsEnabled && policy >= 9 && policy <= 12;
  const bool collectR3 = report && r3StatsEnabled && r3(policy);
  const bool collect = collectR2 || collectR3;
  const bool scopeOn = componentEnabled(policy, m_compID == COMP_Y);
  if (policy < 4) { return; }
  std::array<uint64_t, R2Stats::COUNT> counts{};
  std::array<uint64_t, R3Stats::COUNT> counts3{};
  counts[R2Stats::TU] = m_subSetId == 0;
  counts[R2Stats::CG] = 1;
  counts[R2Stats::COEFF] = m_maxSubPos - m_minSubPos + 1;
  const auto reportR3 = [&]() {
    counts3[R3Stats::TU] = counts[R2Stats::TU];
    counts3[R3Stats::CG] = counts[R2Stats::CG];
    counts3[R3Stats::COEFF] = counts[R2Stats::COEFF];
    counts3[R3Stats::NZ] = counts[R2Stats::NZ];
    counts3[R3Stats::ACTIVE] = counts[R2Stats::ACTIVE];
    counts3[R3Stats::BYPASS] = counts[R2Stats::BYPASS];
    counts3[R3Stats::DIFFERENT] = counts[R2Stats::DIFFERENT];
    counts3[R3Stats::MAPPED] = counts[R2Stats::MAPPED];
    counts3[R3Stats::SCOPE_ON] = scopeOn && m_bdpcm == BdpcmMode::NONE;
    r3Stats().add({policy, int(m_compID), m_width, m_height, m_tsQp, m_tsIntra,
                   int(m_bdpcm), lastSubSet() + 1, m_subSetId}, counts3);
  };
  if (m_bdpcm != BdpcmMode::NONE)
  {
    if (collect)
    {
      for (int s = m_minSubPos; s <= m_maxSubPos; ++s) { counts[R2Stats::NZ] += coeff[blockPos(s)] != 0; }
      if (collectR2) { r2Stats().add({policy, m_tsPoc, int(m_compID), m_width, m_height, m_tsQp, m_tsIntra, int(m_bdpcm)}, counts); }
      if (collectR3) { reportR3(); }
    }
    return;
  }
  static const bool traceEnabled = std::getenv("TS_COND_TRACE") != nullptr;
  const bool debug = trace && traceEnabled;
  if (!adaptive(policy) && !debug && !collect) { return; }
  const int64_t oldState = m_tsState;
  const int64_t oldMargin = m_tsRecentMargin;
  const int selected = selectedMode(policy, m_tsQp, oldState, oldMargin, m_compID == COMP_Y);
  int64_t gain = 0, bestPositive = 0;
  int nonzero = 0, changes = 0, mappedChanges = 0;
  int lastPass1 = m_minSubPos - 1;
  bool significant = false;
  uint64_t hash = 1469598103934665603ULL;
  for (int s = m_minSubPos; s <= m_maxSubPos; ++s)
  {
    significant |= coeff[blockPos(s)] != 0;
    counts[R2Stats::NZ] += coeff[blockPos(s)] != 0;
    if (debug) { hash = (hash ^ uint64_t(int64_t(coeff[blockPos(s)]))) * 1099511628211ULL; }
  }
  const auto modified = [&](int s, int predictorMode) {
    int left, above;
    neighTS(left, above, s, coeff);
    int pred = magnitudePredictorModeTS(predictorMode, s, coeff);
    if (pred < 0) { pred = std::max(std::abs(left), std::abs(above)); }
    return remap(std::abs(int(coeff[blockPos(s)])), pred);
  };
  if (significant)
  {
    for (int s = m_minSubPos; s <= m_maxSubPos && m_tsHistoryBins >= 4; ++s)
    {
      const int a = std::abs(int(coeff[blockPos(s)]));
      if (nonzero || s != m_maxSubPos) { --m_tsHistoryBins; }
      if (a)
      {
        ++nonzero;
        const int mod = modified(s, selected);
        m_tsHistoryBins -= 2 + (mod > 1); // sign, gt1, optional parity
      }
      if (scopeOn && !r3Local(policy))
      {
        const bool noPred = policy == 11 || policy == 12 || r3Adaptive(policy);
        const int contribution = proxyCost(modified(s, 1)) - proxyCost(modified(s, noPred ? 0 : 3));
        gain += contribution;
        bestPositive = std::max(bestPositive, int64_t(contribution));
      }
      if (debug || collect)
      {
        int l, u;
        neighTS(l, u, s, coeff);
        changes += selected != 1 && magnitudePredictorModeTS(selected, s, coeff) != std::max(std::abs(l), std::abs(u));
        mappedChanges += modified(s, selected) != modified(s, 1);
        ++counts[R2Stats::ACTIVE];
        if (collect)
        {
          const int pos = blockPos(s), x = pos % m_width, y = pos / m_width;
          const int offsets[] = {-1, -int(m_width), -int(m_width)-1, -2, -2*int(m_width)};
          const bool valid[] = {x > 0, y > 0, x > 0 && y > 0, x >= 2, y >= 2};
          int values[5], n = 0;
          for (int i = 0; i < 5; ++i)
            if (valid[i])
            {
              ++counts[R2Stats::AVAILABLE];
              const int value = std::abs(int(coeff[pos + offsets[i]]));
              if (value) { values[n++] = value; }
            }
          counts[R2Stats::SUPPORT] += n;
          if (collectR3 && scopeOn && r3Local(policy))
          {
            ++counts3[R3Stats::SUPPORT0 + n];
            const int current = std::max(std::abs(l), std::abs(u));
            const auto local = guardedLocalPredict(current, values, n, m_tsRice, m_maxLog2TrDynamicRange);
            const bool proposed = !equivalentPredictors(current, local.winner);
            counts3[R3Stats::LOCAL_PROPOSED] += proposed;
            counts3[R3Stats::LOCAL_ACCEPT] += proposed && local.margin() > 0;
            counts3[R3Stats::LOCAL_REJECT] += proposed && local.margin() <= 0;
            ++counts3[local.gain > 0 ? R3Stats::LOCAL_GPOS : local.gain < 0 ? R3Stats::LOCAL_GNEG : R3Stats::LOCAL_GZERO];
            ++counts3[R3Stats::LOCAL_B0 + std::min(3, local.bestPositive)];
            ++counts3[local.margin() > 0 ? R3Stats::LOCAL_HPOS : local.margin() < 0 ? R3Stats::LOCAL_HNEG : R3Stats::LOCAL_HZERO];
          }
          bool majority = false;
          for (int i = 0; n >= 3 && i < n; ++i)
          {
            int count = 0;
            for (int j = 0; j < n; ++j) { count += values[i] == values[j]; }
            majority |= 2 * count > n;
          }
          counts[R2Stats::MAJORITY] += majority;
          int p = magnitudePredictorModeTS(selected, s, coeff);
          const int current = std::max(std::abs(l), std::abs(u));
          if (p < 0) { p = current; }
          ++counts[p == current || (p <= 1 && current <= 1) ? R2Stats::PCURRENT : p <= 1 ? R2Stats::PIDENTITY : R2Stats::POTHER];
        }
      }
      lastPass1 = s;
    }
    for (int s = m_minSubPos; s <= m_maxSubPos && m_tsHistoryBins >= 4; ++s)
    {
      const int a = modified(s, selected);
      for (int cutoff = 2; cutoff <= 8; cutoff += 2)
        if (a >= cutoff) { --m_tsHistoryBins; }
    }
  }
  if (verifyBudget)
    CHECK(m_tsHistoryBins != remRegBins, "TS predictor history replay differs from actual syntax budget");
  uint64_t currentRate = 0, nopredRate = 0;
  if (policy == 12)
  {
    if (!m_tsVirtualReady)
    {
      m_tsVirtualCtx = Ctx(static_cast<const BinProbModel_Std *>(nullptr));
      m_tsVirtualCtx.init(Clip3(0, MAX_QP, m_tsQp), I_SLICE);
      m_tsVirtualBins = (m_maxNumCoeff * 7) >> 2;
      m_tsVirtualReady = true;
    }
    Ctx alternative(m_tsVirtualCtx); // Deep copy; never aliases the canonical store.
    int alternativeBins = m_tsVirtualBins;
    FractionalSink current{static_cast<CtxStore<BinProbModel_Std> &>(m_tsVirtualCtx)};
    FractionalSink nopred{static_cast<CtxStore<BinProbModel_Std> &>(alternative)};
    replayCG(*this, coeff, 1, m_tsVirtualBins, m_tsRice, current);
    replayCG(*this, coeff, 0, alternativeBins, m_tsRice, nopred);
    currentRate = current.bits;
    nopredRate = nopred.bits;
    gain = int64_t(currentRate) - int64_t(nopredRate);
    // Keep only the Current branch as next CG's common starting state.
  }
  if (adaptive(policy) && scopeOn) { m_tsState = updateState(policy, oldState, gain); }
  if (r3Adaptive(policy) && scopeOn)
  {
    // A zero/empty CG MUST overwrite the certificate, even when small EWMA
    // values do not decay. Never retain a more distant favorable CG instead.
    m_tsRecentMargin = gain - bestPositive;
  }
  if (collect)
  {
    counts[R2Stats::BYPASS] = significant ? m_maxSubPos - lastPass1 : 0;
    counts[R2Stats::DIFFERENT] = changes;
    counts[R2Stats::MAPPED] = mappedChanges;
    counts[R2Stats::NCG] = selected == 0;
    if (adaptive(policy)) { ++counts[gain > 0 ? R2Stats::GP : gain < 0 ? R2Stats::GN : R2Stats::GZ]; }
    counts[R2Stats::VIRTUAL_C] = currentRate;
    counts[R2Stats::VIRTUAL_N] = nopredRate;
    if (collectR2) { r2Stats().add({policy, m_tsPoc, int(m_compID), m_width, m_height, m_tsQp, m_tsIntra, 0}, counts); }
    if (collectR3)
    {
      counts3[R3Stats::EMPTY_CG] = !significant;
      counts3[R3Stats::NO_ACTIVE_CG] = counts[R2Stats::ACTIVE] == 0;
      if (r3Adaptive(policy) && scopeOn)
      {
        counts3[R3Stats::STATE_POS] = oldState > 0;
        counts3[R3Stats::NOPRED_CG] = selected == 0;
        counts3[R3Stats::CERT_BLOCK] = oldState > 0 && oldMargin <= 0;
        ++counts3[gain > 0 ? R3Stats::GAIN_POS : gain < 0 ? R3Stats::GAIN_NEG : R3Stats::GAIN_ZERO];
        ++counts3[m_tsRecentMargin > 0 ? R3Stats::CERT_POS : m_tsRecentMargin < 0 ? R3Stats::CERT_NEG : R3Stats::CERT_ZERO];
        counts3[R3Stats::GAIN_POS_SUM] = std::max<int64_t>(gain, 0);
        counts3[R3Stats::GAIN_NEG_SUM] = std::max<int64_t>(-gain, 0);
        counts3[R3Stats::BEST_POS_SUM] = bestPositive;
      }
      reportR3();
    }
  }
  // Opt-in small-input debugging only: identical encoder/decoder lines are a state audit.
  if (debug)
    std::fprintf(stderr, "TS_COND c=%d w=%u h=%u q=%d cg=%d policy=%d state=%lld selected=%d gain=%lld next=%lld bins=%d last=%d changes=%d mapped=%d hash=%llu virtual_c=%llu virtual_n=%llu\n",
                 int(m_compID), m_width, m_height, m_tsQp, m_subSetId, policy, (long long)oldState, selected, (long long)gain,
                 (long long)m_tsState, m_tsHistoryBins, lastPass1, changes, mappedChanges, (unsigned long long)hash,
                 (unsigned long long)currentRate, (unsigned long long)nopredRate);
  if (debug && r3(policy))
    std::fprintf(stderr, "TS_R3_CERT c=%d w=%u h=%u cg=%d policy=%d scope=%d prev=%lld best=%lld next=%lld\n",
                 int(m_compID), m_width, m_height, m_subSetId, policy, scopeOn,
                 (long long)oldMargin, (long long)bestPositive, (long long)m_tsRecentMargin);
}
// R4 is stateless. Only final-writer observation / opt-in debug uses this replay.
// RDOQ calls return immediately, including discarded and all-zero CG trials.
void CoeffCodingContext::finishTsR4CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report)
{
  using namespace TsFixedPrediction;
  static const bool statsEnabled = std::getenv("TS_R4_STATS") && std::strcmp(std::getenv("TS_R4_STATS"), "0");
  static const bool traceEnabled = std::getenv("TS_COND_TRACE") != nullptr;
  const bool collect = report && statsEnabled, debug = trace && traceEnabled;
  if (!collect && !debug) { return; }
  const int policy = mode();
  std::array<uint64_t, R4Stats::COUNT> counts{};
  counts[R4Stats::TU] = m_subSetId == 0;
  counts[R4Stats::CG] = 1;
  counts[R4Stats::COEFF] = m_maxSubPos - m_minSubPos + 1;
  counts[R4Stats::SCOPE] = m_bdpcm == BdpcmMode::NONE;
  uint64_t hash = 1469598103934665603ULL;
  for (int s = m_minSubPos; s <= m_maxSubPos; ++s)
  {
    const int q = coeff[blockPos(s)];
    counts[R4Stats::NZ] += q != 0;
    if (debug) { hash = (hash ^ uint64_t(int64_t(q))) * 1099511628211ULL; }
  }
  const bool significant = counts[R4Stats::NZ] != 0;
  counts[R4Stats::EMPTY] = !significant;
  int last = m_minSubPos - 1, seen = 0;
  int levels[1 << MLS_CG_SIZE] = {};
  if (significant && m_bdpcm == BdpcmMode::NONE)
  {
    for (int s = m_minSubPos; s <= m_maxSubPos && m_tsHistoryBins >= 4; ++s)
    {
      const auto r = r4PredictionTS(policy, s, coeff);
      const int a = std::abs(int(coeff[blockPos(s)]));
      const int mod = levels[s - m_minSubPos] = remap(a, r.predictor);
      if (seen || s != m_maxSubPos) { --m_tsHistoryBins; }
      if (a) { ++seen; m_tsHistoryBins -= 2 + (mod > 1); }
      ++counts[R4Stats::ACTIVE];
      counts[R4Stats::DIFFERENT] += !equivalentPredictors(r.predictor, r.current);
      counts[R4Stats::MAPPED] += mod != remap(a, r.current);
      counts[R4Stats::PARENT_DIFFERENT] += !equivalentPredictors(r.predictor, r.parent);
      counts[R4Stats::PARENT_MAPPED] += mod != remap(a, r.parent);
      if (collect)
      {
        ++counts[equivalentPredictors(r.predictor, r.current) ? R4Stats::PCURRENT : r.predictor <= 1 ? R4Stats::PIDENTITY : R4Stats::POTHER];
        ++counts[equivalentPredictors(r.parent, r.current) ? R4Stats::R3_CURRENT : r.parent <= 1 ? R4Stats::R3_IDENTITY : R4Stats::R3_OTHER];
        const bool proposed = !equivalentPredictors(r.original.winner, r.current);
        counts[R4Stats::R3_PROPOSED] += proposed;
        counts[R4Stats::R3_ACCEPTED] += proposed && r.original.margin() > 0;
        counts[R4Stats::R3_REJECTED] += proposed && r.original.margin() <= 0;
        counts[R4Stats::SUPPRESSED] += r.suppressed;
        counts[R4Stats::ATTEMPTED] += r.attempted;
        counts[R4Stats::ACCEPTED] += r.accepted;
        counts[R4Stats::RESCUE] += r.rescue;
        ++counts[R4Stats::SUPPORT0 + r.support];
        if (r.attempted)
        {
          ++counts[r.gain > 0 ? R4Stats::GPOS : r.gain < 0 ? R4Stats::GNEG : R4Stats::GZERO];
          ++counts[r.margin() > 0 ? R4Stats::HPOS : r.margin() < 0 ? R4Stats::HNEG : R4Stats::HZERO];
          ++counts[R4Stats::B0 + std::min(3, r.bestPositive)];
        }
        if (policy == 20) { ++counts[r.direction < 0 ? R4Stats::DIR_BOUNDARY : R4Stats::DIR_TIE + r.direction]; }
        if (policy >= 21) { ++counts[R4Stats::MODEL_R3 + r.model]; }
        if (policy == 22)
        {
          const int pos = blockPos(s), x = pos % m_width, y = pos / m_width;
          if (x && y)
          {
            const auto read = [&](int xx, int yy) { return xx < 0 || yy < 0 ? 0 : int(coeff[xx + yy * m_width]); };
            const int l = read(x - 1, y), u = read(x, y - 1), d = read(x - 1, y - 1);
            ++counts[!l || !u || !d ? R4Stats::SIGN_ZERO : ((l < 0) == (u < 0) && (l < 0) == (d < 0)) ? R4Stats::SIGN_SAME : R4Stats::SIGN_OPPOSITE];
            const int plane = r4Expert(read, x, y, m_tsRice, m_maxLog2TrDynamicRange, 4);
            const int gradient = predict(2, x, y, std::abs(l), std::abs(u), std::abs(d), 0, 0);
            counts[R4Stats::PLANE_VS_GRADIENT] += !equivalentPredictors(plane, gradient);
            bool novel = plane > 1;
            for (int k = 0; k < 5; ++k) { novel &= plane != std::abs(read(x + r4Dx[k], y + r4Dy[k])); }
            counts[R4Stats::PLANE_NEW_NONIDENTITY] += novel;
          }
        }
        ++counts[r.predictor == a ? R4Stats::HIT : r.predictor < a ? R4Stats::UNDER : R4Stats::OVER];
        counts[R4Stats::ABS_ERROR] += std::abs(r.predictor - a);
        ++counts[mod <= 2 ? R4Stats::MOD0 + mod : R4Stats::MOD_HIGH];
        const int gain = syntaxCost(remap(a, r.current), m_tsRice, m_maxLog2TrDynamicRange) - syntaxCost(mod, m_tsRice, m_maxLog2TrDynamicRange);
        counts[gain >= 0 ? R4Stats::COST_POS : R4Stats::COST_NEG] += std::abs(gain);
      }
      last = s;
    }
    // Pass 2 cannot extend beyond pass 1: only the remaining regular budget decreases.
    for (int s = m_minSubPos; s <= m_maxSubPos && m_tsHistoryBins >= 4; ++s)
    {
      CHECK(s > last, "R4 replay accessed level outside pass 1");
      for (int cutoff = 2; cutoff <= 8; cutoff += 2)
        if (levels[s - m_minSubPos] >= cutoff) { --m_tsHistoryBins; }
    }
    counts[R4Stats::BYPASS] = m_maxSubPos - last;
  }
  if (verifyBudget && m_bdpcm == BdpcmMode::NONE)
    CHECK(m_tsHistoryBins != remRegBins, "R4 diagnostic replay differs from native syntax budget");
  if (collect)
    r4Stats().add({policy, int(m_compID), m_width, m_height, m_tsQp, m_tsIntra,
                  int(m_bdpcm), lastSubSet() + 1, m_subSetId}, counts);
  if (debug && m_bdpcm == BdpcmMode::NONE)
    std::fprintf(stderr, "TS_COND c=%d w=%u h=%u q=%d cg=%d policy=%d state=0 selected=%d gain=0 next=0 bins=%d last=%d changes=%llu mapped=%llu hash=%llu virtual_c=0 virtual_n=0\n",
                 int(m_compID), m_width, m_height, m_tsQp, m_subSetId, policy, policy, m_tsHistoryBins, last,
                 (unsigned long long)counts[R4Stats::DIFFERENT], (unsigned long long)counts[R4Stats::MAPPED], (unsigned long long)hash);
}
// R8 replay observes final coefficients only; none of these counters affect RDOQ.
void CoeffCodingContext::finishTsR8CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report)
{
  using namespace TsFixedPrediction;
  static const bool enabled = std::getenv("TS_R8_STATS") && std::strcmp(std::getenv("TS_R8_STATS"), "0");
  static const bool tracing = std::getenv("TS_R8_TRACE") && std::strcmp(std::getenv("TS_R8_TRACE"), "0");
  const bool collect = report && enabled, debug = trace && tracing;
  const int publicMode = r8PublicMode(mode());
  if (!collect && !debug && publicMode != 22) { return; }
  const auto key = [&](int n, int cutoff) -> R8Stats::Key {
    return {publicMode,int(m_compID),m_width,m_height,m_tsQp,m_tsIntra,int(m_bdpcm),lastSubSet()+1,m_subSetId,n,cutoff};
  };
  std::array<int64_t,R8Stats::COUNT> census{};
  census[R8Stats::TU] = m_subSetId == 0; census[R8Stats::CG] = 1;
  census[R8Stats::COEFF] = m_maxSubPos - m_minSubPos + 1;
  uint64_t hash = 1469598103934665603ULL;
  for (int s = m_minSubPos; s <= m_maxSubPos; ++s)
  {
    const int q = coeff[blockPos(s)]; census[R8Stats::NZ] += q != 0;
    hash = (hash ^ uint64_t(int64_t(q))) * 1099511628211ULL;
  }
  census[R8Stats::EMPTY] = census[R8Stats::NZ] == 0;
  if (collect) { r8Stats().add(key(-1,-1),census); }
  struct NullSink
  {
    void encodeBin(unsigned, unsigned) {}
    void encodeBinEP(unsigned) {}
    void encodeRemAbsEP(unsigned, unsigned, unsigned, unsigned) {}
  } sink;
  auto copy = *this;
  const auto path = replayRateCG(copy,coeff,[&](int s) { return ratePredictor(copy,s,coeff); },m_tsHistoryBins,m_tsRice,sink);
  if (verifyBudget) { CHECK(m_tsHistoryBins != remRegBins, "R8 diagnostic budget mismatch"); }
  if ((collect || debug) && m_bdpcm == BdpcmMode::NONE && census[R8Stats::NZ])
    for (int s = m_minSubPos; s <= m_maxSubPos; ++s)
    {
      const int cutoff = s <= path.pass2 ? 10 : s <= path.pass1 ? 2 : 0;
      const int a = std::abs(int(coeff[blockPos(s)]));
      const auto d = r8PredictionTS(publicMode,s,coeff);
      hash = (hash ^ uint64_t(d.predictor + (cutoff << 20))) * 1099511628211ULL;
      if (!collect) { continue; }
      std::array<int64_t,R8Stats::COUNT> v{};
      v[R8Stats::COEFF] = 1; v[R8Stats::NZ] = a != 0;
      if (cutoff)
      {
        int parent = d.current;
        const int parents[] = {0,0,1,1,1,4,4,0,0,0,0,8,10,1,13,0,1,1,17,16,19,16,21,0,1};
        if (publicMode == 23) { parent = magnitudePredictorModeTS(13,s,coeff); }
        else if (parents[publicMode]) { parent = r8PredictionTS(parents[publicMode],s,coeff).predictor; }
        else { const auto pd = ratePredictionTS(s,coeff); parent = publicMode == 1 || publicMode == 15 ? pd.winner : pd.predictor; }
        const int r3p = magnitudePredictorModeTS(13,s,coeff);
        const int mod = remap(a,d.predictor);
        v[R8Stats::ACTIVE] = 1; v[R8Stats::ACTIVE_NZ] = a != 0;
        v[d.predictor == d.current ? R8Stats::PCURRENT : d.predictor == 0 ? R8Stats::PIDENTITY : R8Stats::POTHER] = 1;
        v[R8Stats::VS_CURRENT] = !equivalentPredictors(d.predictor,d.current);
        v[R8Stats::VS_PARENT] = !equivalentPredictors(d.predictor,parent);
        v[R8Stats::VS_R3] = !equivalentPredictors(d.predictor,r3p);
        v[R8Stats::CURRENT_IDENTITY] = d.current == 0;
        v[R8Stats::MAP_CURRENT] = mod != remap(a,d.current);
        v[R8Stats::MAP_PARENT] = mod != remap(a,parent);
        v[R8Stats::MAP_R3] = mod != remap(a,r3p);
        v[mod == 0 ? R8Stats::MOD0 : mod == 1 ? R8Stats::MOD1 : mod == 2 ? R8Stats::MOD2 : R8Stats::MODHIGH] = 1;
        int l,u; neighTS(l,u,s,coeff); v[R8Stats::LU_ONLY] = d.n == 2 && l && u;
        if (d.count)
        {
          const auto p0 = ratePredictionTS(s,coeff,publicMode == 23);
          bool inP0 = false;
          for (int k = 0; k < p0.count; ++k) { inP0 |= equivalentPredictors(d.predictor,p0.candidates[k]); }
          v[R8Stats::NEW_CANDIDATE] = !inP0;
          v[R8Stats::VS_RAW] = d.predictor != d.rawWinner;
          const bool accepted = d.rawWinner != d.current && d.margin > 0;
          bool parentAccepted = p0.accepted();
          if (parents[publicMode])
          {
            const auto pd = r8PredictionTS(parents[publicMode],s,coeff);
            parentAccepted = pd.rawWinner != pd.current && pd.margin > 0;
          }
          v[R8Stats::GUARD_VS_PARENT] = accepted != parentAccepted;
          v[d.margin < 0 ? R8Stats::MARGIN_NEG : d.margin == 0 ? R8Stats::MARGIN_ZERO :
            d.margin < (1 << SCALE_BITS) ? R8Stats::MARGIN_LT1 : R8Stats::MARGIN_GE1] = 1;
          for (int k = 0; k < d.count; ++k)
            if (d.candidates[k] == d.predictor)
            {
              v[R8Stats::SELECTED_SCORE] = d.scores[k];
              if (publicMode == 17 || publicMode == 18) { v[R8Stats::SELECTED_REGRET] = d.regrets[k]; }
            }
          v[d.rawWinner == d.current ? R8Stats::RAW_CURRENT : d.rawWinner == 0 ? R8Stats::RAW_IDENTITY : R8Stats::RAW_OTHER] = 1;
          if (d.rawWinner != d.current)
            v[d.margin > 0 ? R8Stats::ACCEPT : d.rawWinner == 0 ? R8Stats::REJECT_IDENTITY : R8Stats::REJECT_OTHER] = 1;
          int64_t currentScore = 0;
          for (int k = 0; k < d.count; ++k) { if (d.candidates[k] == d.current) { currentScore = d.scores[k]; } }
          for (int k = 0; k < d.count; ++k)
            if (d.candidates[k] != d.current && d.scores[k] == currentScore) { v[R8Stats::TIE_CURRENT] = 1; }
          v[R8Stats::GAIN_Q15] = d.gain; v[R8Stats::MARGIN_Q15] = d.margin; v[R8Stats::CANDIDATES] = d.count;
        }
      }
      r8Stats().add(key(d.n,cutoff),v);
    }
  if (debug)
    std::fprintf(stderr,"TS_R8_TRACE mode=%d c=%d w=%u h=%u qp=%d cg=%d bdpcm=%d pass1=%d pass2=%d bins=%d hash=%llu\n",
      publicMode,int(m_compID),m_width,m_height,m_tsQp,m_subSetId,int(m_bdpcm),path.pass1,path.pass2,m_tsHistoryBins,(unsigned long long)hash);
  // Algorithmic state, independent of observation switches. The old weights
  // above were frozen for ALL decisions in this CG, including final-q replay.
  if (publicMode == 22 && m_bdpcm == BdpcmMode::NONE)
  {
    int n10 = 0, n2 = 0;
    for (int s = m_minSubPos; s <= m_maxSubPos; ++s)
      if (coeff[blockPos(s)] && s <= path.pass1) { if (s <= path.pass2) { ++n10; } else { ++n2; } }
    if (n10 || n2)
    {
      m_tsPath10 = std::max(1,m_tsPath10 / 2 + n10);
      m_tsPath2 = std::max(1,m_tsPath2 / 2 + n2);
    }
    CHECK(m_tsPath10 > 2 * (1 << m_log2CGSize) || m_tsPath2 > 2 * (1 << m_log2CGSize), "C02 weight bound");
    if (debug)
      std::fprintf(stderr,"TS_R8_PATH cg=%d n10=%d n2=%d next10=%d next2=%d\n",m_subSetId,n10,n2,m_tsPath10,m_tsPath2);
  }
}

void CoeffCodingContext::finishTsR6CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report)
{
  using namespace TsFixedPrediction;
  static const bool statsEnabled = std::getenv("TS_R6_STATS") && std::strcmp(std::getenv("TS_R6_STATS"), "0");
  static const bool traceEnabled = std::getenv("TS_COND_TRACE") != nullptr;
  const bool collect = report && statsEnabled, debug = trace && traceEnabled;
  if (!collect && !debug) { return; }
  const int policy = mode();
  std::array<uint64_t, R6Stats::COUNT> counts{};
  counts[R6Stats::TU] = m_subSetId == 0;
  counts[R6Stats::CG] = 1;
  counts[R6Stats::COEFF] = m_maxSubPos - m_minSubPos + 1;
  counts[R6Stats::SCOPE] = m_bdpcm == BdpcmMode::NONE;
  uint64_t hash = 1469598103934665603ULL;
  for (int s = m_minSubPos; s <= m_maxSubPos; ++s)
  {
    const int q = coeff[blockPos(s)];
    counts[R6Stats::NZ] += q != 0;
    if (debug) { hash = (hash ^ uint64_t(int64_t(q))) * 1099511628211ULL; }
  }
  const bool significant = counts[R6Stats::NZ] != 0;
  counts[R6Stats::EMPTY] = !significant;
  int last = m_minSubPos - 1, seen = 0;
  int levels[1 << MLS_CG_SIZE] = {};
  if (significant && m_bdpcm == BdpcmMode::NONE)
  {
    for (int s = m_minSubPos; s <= m_maxSubPos && m_tsHistoryBins >= 4; ++s)
    {
      const auto r = r6PredictionTS(policy, s, coeff);
      const int a = std::abs(int(coeff[blockPos(s)]));
      const int mod = levels[s - m_minSubPos] = remap(a, r.predictor);
      if (seen || s != m_maxSubPos) { --m_tsHistoryBins; }
      if (a) { ++seen; m_tsHistoryBins -= 2 + (mod > 1); }
      ++counts[R6Stats::ACTIVE];
      counts[R6Stats::ACTIVE_NZ] += a != 0;
      counts[R6Stats::DIFFERENT] += !equivalentPredictors(r.predictor, r.current);
      counts[R6Stats::MAPPED] += mod != remap(a, r.current);
      const bool changed = !equivalentPredictors(r.predictor, r.parent);
      const bool mapped = mod != remap(a, r.parent);
      counts[R6Stats::PARENT_DIFFERENT] += changed;
      counts[R6Stats::PARENT_MAPPED] += mapped;
      if (collect)
      {
        ++counts[equivalentPredictors(r.predictor, r.current) ? R6Stats::PCURRENT : r.predictor <= 1 ? R6Stats::PIDENTITY : R6Stats::POTHER];
        counts[R6Stats::R3_PROPOSED] += r.proposed;
        counts[R6Stats::R3_ACCEPTED] += r.parentAccepted;
        counts[R6Stats::R3_REJECTED] += r.proposed && !r.parentAccepted;
        counts[R6Stats::ATTEMPTED] += r.attempted;
        if (r.support >= 3)
        {
          ++counts[r.parentAccepted ? R6Stats::DENSE_ACCEPTED : r.proposed ? R6Stats::DENSE_REJECTED : R6Stats::DENSE_CURRENT];
          if (policy <= 26 && !r.parentAccepted && (policy == 25 || r.proposed))
            ++counts[r.proposed ? R6Stats::FALLBACK_REJECTED : R6Stats::FALLBACK_CURRENT];
        }
        ++counts[r.currentHits == 0 ? R6Stats::CURRENT_HITS0 : r.currentHits == 1 ? R6Stats::CURRENT_HITS1 : R6Stats::CURRENT_HITS_MULTI];
        counts[R6Stats::SCORE_TIE] += r.scoreTieCurrent;
        ++counts[R6Stats::SUPPORT0 + r.support];
        counts[R6Stats::MAPPED_N0 + r.support] += mapped;
        if (r.luOnly)
        {
          ++counts[R6Stats::LU_ONLY];
          const int pos = blockPos(s);
          const bool equal = std::abs(int(coeff[pos-1])) == std::abs(int(coeff[pos-m_width]));
          ++counts[equal ? R6Stats::LU_EQUAL : R6Stats::LU_UNEQUAL];
          counts[R6Stats::LU_DIFFERENT] += changed;
          counts[R6Stats::LU_MAPPED] += mapped;
        }
        ++counts[r.predictor == a ? R6Stats::HIT : r.predictor < a ? R6Stats::UNDER : R6Stats::OVER];
        counts[R6Stats::ABS_ERROR] += std::abs(r.predictor - a);
        ++counts[mod == 0 ? R6Stats::MOD0 : mod == 1 ? R6Stats::MOD1 : mod == 2 ? R6Stats::MOD2 : R6Stats::MOD_HIGH];
        const int cost = syntaxCost(mod, m_tsRice, m_maxLog2TrDynamicRange);
        const int gain = syntaxCost(remap(a, r.current), m_tsRice, m_maxLog2TrDynamicRange) - cost;
        const int parentGain = syntaxCost(remap(a, r.parent), m_tsRice, m_maxLog2TrDynamicRange) - cost;
        counts[gain >= 0 ? R6Stats::COST_POS : R6Stats::COST_NEG] += std::abs(gain);
        counts[parentGain >= 0 ? R6Stats::PARENT_COST_POS : R6Stats::PARENT_COST_NEG] += std::abs(parentGain);
      }
      last = s;
    }
    for (int s = m_minSubPos; s <= m_maxSubPos && m_tsHistoryBins >= 4; ++s)
    {
      CHECK(s > last, "R6 replay accessed level outside pass 1");
      for (int cutoff = 2; cutoff <= 8; cutoff += 2)
        if (levels[s - m_minSubPos] >= cutoff) { --m_tsHistoryBins; }
    }
    counts[R6Stats::BYPASS] = m_maxSubPos - last;
  }
  if (verifyBudget && m_bdpcm == BdpcmMode::NONE)
    CHECK(m_tsHistoryBins != remRegBins, "R6 diagnostic replay differs from native syntax budget");
  if (collect)
    r6Stats().add({policy, int(m_compID), m_width, m_height, m_tsQp, m_tsIntra,
                  int(m_bdpcm), lastSubSet() + 1, m_subSetId}, counts);
  if (debug && m_bdpcm == BdpcmMode::NONE)
    std::fprintf(stderr, "TS_COND c=%d w=%u h=%u q=%d cg=%d policy=%d state=0 selected=%d gain=0 next=0 bins=%d last=%d changes=%llu mapped=%llu hash=%llu virtual_c=0 virtual_n=0\n",
                 int(m_compID), m_width, m_height, m_tsQp, m_subSetId, policy, policy, m_tsHistoryBins, last,
                 (unsigned long long)counts[R6Stats::DIFFERENT], (unsigned long long)counts[R6Stats::MAPPED], (unsigned long long)hash);
}

// R5 pure predictions never consume this diagnostic budget. No RDOQ history writes.
void CoeffCodingContext::finishTsR5CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report)
{
  using namespace TsFixedPrediction;
  static const bool statsEnabled = std::getenv("TS_R5_STATS") && std::strcmp(std::getenv("TS_R5_STATS"), "0");
  static const bool traceEnabled = std::getenv("TS_COND_TRACE") != nullptr;
  const bool collect = report && statsEnabled, debug = trace && traceEnabled;
  if (!collect && !debug) { return; }
  const int policy = mode();
  std::array<uint64_t, R5Stats::COUNT> counts{};
  counts[R5Stats::TU] = m_subSetId == 0;
  counts[R5Stats::CG] = 1;
  counts[R5Stats::COEFF] = m_maxSubPos - m_minSubPos + 1;
  counts[R5Stats::SCOPE] = m_bdpcm == BdpcmMode::NONE;
  uint64_t hash = 1469598103934665603ULL;
  for (int s = m_minSubPos; s <= m_maxSubPos; ++s)
  {
    const int q = coeff[blockPos(s)];
    counts[R5Stats::NZ] += q != 0;
    if (debug) { hash = (hash ^ uint64_t(int64_t(q))) * 1099511628211ULL; }
  }
  const bool significant = counts[R5Stats::NZ] != 0;
  counts[R5Stats::EMPTY] = !significant;
  int last = m_minSubPos - 1, seen = 0;
  int levels[1 << MLS_CG_SIZE] = {};
  if (significant && m_bdpcm == BdpcmMode::NONE)
  {
    for (int s = m_minSubPos; s <= m_maxSubPos && m_tsHistoryBins >= 4; ++s)
    {
      const auto r = r5PredictionTS(policy, s, coeff);
      const int a = std::abs(int(coeff[blockPos(s)]));
      const int mod = levels[s - m_minSubPos] = remap(a, r.predictor);
      if (seen || s != m_maxSubPos) { --m_tsHistoryBins; }
      if (a) { ++seen; m_tsHistoryBins -= 2 + (mod > 1); }
      ++counts[R5Stats::ACTIVE];
      counts[R5Stats::DIFFERENT] += !equivalentPredictors(r.predictor, r.current);
      counts[R5Stats::MAPPED] += mod != remap(a, r.current);
      const bool changed = !equivalentPredictors(r.predictor, r.parent);
      const bool parentActive = !equivalentPredictors(r.parent, r.current);
      counts[R5Stats::PARENT_DIFFERENT] += changed;
      counts[R5Stats::PARENT_MAPPED] += mod != remap(a, r.parent);
      if (collect)
      {
        ++counts[equivalentPredictors(r.predictor, r.current) ? R5Stats::PCURRENT : r.predictor <= 1 ? R5Stats::PIDENTITY : R5Stats::POTHER];
        ++counts[parentActive ? (r.parent <= 1 ? R5Stats::R3_IDENTITY : R5Stats::R3_OTHER) : R5Stats::R3_CURRENT];
        const bool proposed = !equivalentPredictors(r.original.winner, r.current);
        counts[R5Stats::R3_PROPOSED] += proposed;
        counts[R5Stats::R3_ACCEPTED] += proposed && r.original.margin() > 0;
        counts[R5Stats::R3_REJECTED] += proposed && r.original.margin() <= 0;
        counts[R5Stats::ATTEMPTED] += r.attempted;
        counts[R5Stats::ACCEPTED] += r.accepted;
        counts[R5Stats::REORDER] += policy == 23 && parentActive && changed;
        counts[R5Stats::RESCUE] += policy == 23 && !parentActive && changed;
        counts[R5Stats::VETO] += policy == 24 && r.accepted;
        counts[R5Stats::VETO_IDENTITY] += policy == 24 && r.accepted && r.parent <= 1;
        counts[R5Stats::VETO_OTHER] += policy == 24 && r.accepted && r.parent > 1;
        ++counts[R5Stats::SUPPORT0 + r.support];
        if (r.attempted)
        {
          ++counts[r.gain > 0 ? R5Stats::GPOS : r.gain < 0 ? R5Stats::GNEG : R5Stats::GZERO];
          ++counts[r.margin() > 0 ? R5Stats::HPOS : r.margin() < 0 ? R5Stats::HNEG : R5Stats::HZERO];
          ++counts[R5Stats::B0 + std::min(3, r.bestPositive)];
        }
        ++counts[r.predictor == a ? R5Stats::HIT : r.predictor < a ? R5Stats::UNDER : R5Stats::OVER];
        counts[R5Stats::ABS_ERROR] += std::abs(r.predictor - a);
        ++counts[mod == 0 ? R5Stats::MOD0 : mod == 1 ? R5Stats::MOD1 : mod == 2 ? R5Stats::MOD2 : R5Stats::MOD_HIGH];
        const int cost = syntaxCost(mod, m_tsRice, m_maxLog2TrDynamicRange);
        const int gain = syntaxCost(remap(a, r.current), m_tsRice, m_maxLog2TrDynamicRange) - cost;
        const int parentGain = syntaxCost(remap(a, r.parent), m_tsRice, m_maxLog2TrDynamicRange) - cost;
        counts[gain >= 0 ? R5Stats::COST_POS : R5Stats::COST_NEG] += std::abs(gain);
        counts[parentGain >= 0 ? R5Stats::PARENT_COST_POS : R5Stats::PARENT_COST_NEG] += std::abs(parentGain);
      }
      last = s;
    }
    for (int s = m_minSubPos; s <= m_maxSubPos && m_tsHistoryBins >= 4; ++s)
    {
      CHECK(s > last, "R5 replay accessed level outside pass 1");
      for (int cutoff = 2; cutoff <= 8; cutoff += 2)
        if (levels[s - m_minSubPos] >= cutoff) { --m_tsHistoryBins; }
    }
    counts[R5Stats::BYPASS] = m_maxSubPos - last;
  }
  if (verifyBudget && m_bdpcm == BdpcmMode::NONE)
    CHECK(m_tsHistoryBins != remRegBins, "R5 diagnostic replay differs from native syntax budget");
  if (collect)
    r5Stats().add({policy, int(m_compID), m_width, m_height, m_tsQp, m_tsIntra,
                  int(m_bdpcm), lastSubSet() + 1, m_subSetId}, counts);
  if (debug && m_bdpcm == BdpcmMode::NONE)
    std::fprintf(stderr, "TS_COND c=%d w=%u h=%u q=%d cg=%d policy=%d state=0 selected=%d gain=0 next=0 bins=%d last=%d changes=%llu mapped=%llu hash=%llu virtual_c=0 virtual_n=0\n",
                 int(m_compID), m_width, m_height, m_tsQp, m_subSetId, policy, policy, m_tsHistoryBins, last,
                 (unsigned long long)counts[R5Stats::DIFFERENT], (unsigned long long)counts[R5Stats::MAPPED], (unsigned long long)hash);
}
#endif

void CoeffCodingContext::initSubblock(int SubsetId, bool sigGroupFlag)
{
#if JVET_BJUT_TS_FIXED_PREDICTOR
  m_tsExpertCache.clear();
#endif
  m_subSetId   = SubsetId;
  m_subSetPos  = m_scanCG[m_subSetId].idx;
  m_subSetPosY = m_subSetPos / m_widthInGroups;
  m_subSetPosX = m_subSetPos - (m_subSetPosY * m_widthInGroups);
  m_minSubPos  = m_subSetId << m_log2CGSize;
  m_maxSubPos  = m_minSubPos + (1 << m_log2CGSize) - 1;
  if (sigGroupFlag)
  {
    m_sigCoeffGroupFlag.set(m_subSetPos);
  }
  unsigned CGPosY   = m_subSetPosY;
  unsigned CGPosX   = m_subSetPosX;
  unsigned sigRight = unsigned((CGPosX + 1) < m_widthInGroups ? m_sigCoeffGroupFlag[m_subSetPos + 1] : false);
  unsigned sigLower =
    unsigned((CGPosY + 1) < m_heightInGroups ? m_sigCoeffGroupFlag[m_subSetPos + m_widthInGroups] : false);
  m_sigGroupCtxId         = Ctx::SigCoeffGroup[to_underlying(m_chType)](sigRight | sigLower);
  unsigned sigLeft        = unsigned(CGPosX > 0 ? m_sigCoeffGroupFlag[m_subSetPos - 1] : false);
  unsigned sigAbove       = unsigned(CGPosY > 0 ? m_sigCoeffGroupFlag[m_subSetPos - m_widthInGroups] : false);
  m_sigGroupCtxIdTS       = Ctx::TsSigCoeffGroup(sigLeft + sigAbove);
  m_sigGroupCtxIdSwitch   = Ctx::SigCoeffGroupCtxSetSwitch[to_underlying(m_chType)](sigRight | sigLower);
  m_sigGroupCtxIdTSSwitch = Ctx::TsSigCoeffGroupCtxSetSwitch(sigLeft + sigAbove);
}

void DeriveCtx::CtxSplit(const CodingStructure &cs, Partitioner &partitioner, unsigned &ctxSpl, unsigned &ctxQt,
                         unsigned &ctxHv, unsigned &ctxHorBt, unsigned &ctxVerBt, bool *_canSplit /*= nullptr */) const
{
  const CodingUnit *cuLeft  = cuRestrictedLeft[to_underlying(partitioner.chType)];
  const CodingUnit *cuAbove = cuRestrictedAbove[to_underlying(partitioner.chType)];

  bool canSplit[6];

  if (_canSplit == nullptr)
  {
    partitioner.canSplit(cs, canSplit[0], canSplit[1], canSplit[2], canSplit[3], canSplit[4], canSplit[5]);
  }
  else
  {
    memcpy(canSplit, _canSplit, 6 * sizeof(bool));
  }

  ///////////////////////
  // CTX do split (0-8)
  ///////////////////////
  const unsigned widthCurr  = partitioner.currArea().block(partitioner.chType).width;
  const unsigned heightCurr = partitioner.currArea().block(partitioner.chType).height;

  ctxSpl = 0;

  if (cuLeft)
  {
    const unsigned heightLeft = cuLeft->block(partitioner.chType).height;
    ctxSpl += (heightLeft < heightCurr ? 1 : 0);
  }
  if (cuAbove)
  {
    const unsigned widthAbove = cuAbove->block(partitioner.chType).width;
    ctxSpl += (widthAbove < widthCurr ? 1 : 0);
  }

  unsigned numSplit = 0;
  if (canSplit[1])
  {
    numSplit += 2;
  }
  if (canSplit[2])
  {
    numSplit += 1;
  }
  if (canSplit[3])
  {
    numSplit += 1;
  }
  if (canSplit[4])
  {
    numSplit += 1;
  }
  if (canSplit[5])
  {
    numSplit += 1;
  }

  if (numSplit > 0)
  {
    numSplit--;
  }

  ctxSpl += 3 * (numSplit >> 1);

  int maxWidthHeight = std::max(partitioner.currArea().lwidth(), partitioner.currArea().lheight());
  if (partitioner.chType == ChannelType::LUMA && partitioner.currPartIdx() == 1 && partitioner.currBtDepth == 1 &&
      partitioner.currArea().lx() + maxWidthHeight <= cs.picture->lwidth() &&
      partitioner.currArea().ly() + maxWidthHeight <= cs.picture->lheight())
  {
    const PartLevel &partLevel = partitioner.currPartLevel();
    if ((partLevel.split == CU_HORZ_SPLIT && partLevel.firstSubPartSplit == CU_VERT_SPLIT) ||
        (partLevel.split == CU_VERT_SPLIT && partLevel.firstSubPartSplit == CU_HORZ_SPLIT))
    {
      ctxSpl = 9;
    }
  }

  //////////////////////////
  // CTX is qt split (0-5)
  //////////////////////////
  ctxQt = (cuLeft && cuLeft->qtDepth > partitioner.currQtDepth) ? 1 : 0;
  ctxQt += (cuAbove && cuAbove->qtDepth > partitioner.currQtDepth) ? 1 : 0;
  ctxQt += partitioner.currQtDepth < 2 ? 0 : 3;

  ////////////////////////////
  // CTX is ver split (0-4)
  ////////////////////////////
  ctxHv = 0;

  const unsigned numHor = (canSplit[2] ? 1 : 0) + (canSplit[4] ? 1 : 0);
  const unsigned numVer = (canSplit[3] ? 1 : 0) + (canSplit[5] ? 1 : 0);

  if (numVer == numHor)
  {
    const Area &area = partitioner.currArea().block(partitioner.chType);

    const unsigned wAbove = cuAbove ? cuAbove->block(partitioner.chType).width : 1;
    const unsigned hLeft  = cuLeft ? cuLeft->block(partitioner.chType).height : 1;

    const unsigned depAbove = area.width / wAbove;
    const unsigned depLeft  = area.height / hLeft;

    if (depAbove == depLeft || !cuLeft || !cuAbove)
    {
      ctxHv = 0;
    }
    else if (depAbove < depLeft)
    {
      ctxHv = 1;
    }
    else
    {
      ctxHv = 2;
    }
  }
  else if (numVer < numHor)
  {
    ctxHv = 3;
  }
  else
  {
    ctxHv = 4;
  }

  //////////////////////////
  // CTX is h/v bt (0-3)
  //////////////////////////
  ctxHorBt = (partitioner.currMtDepth <= 1 ? 1 : 0);
  ctxVerBt = (partitioner.currMtDepth <= 1 ? 3 : 2);
}

unsigned DeriveCtx::CtxQtCbf(const CompID compID, const bool prevCbf)
{
  if (compID == COMP_Cr)
  {
    return (prevCbf ? 1 : 0);
  }
  return 0;
}

unsigned DeriveCtx::CtxInterDir(const CodingUnit &cu) const
{
  return (MAX_CU_DEPTH - ((floorLog2(cu.lumaSize().width) + floorLog2(cu.lumaSize().height) + 1) >> 1));
}

unsigned DeriveCtx::CtxAffineFlag(const CodingUnit &cu) const
{
  unsigned ctxId = 0;

  const CodingUnit *cuLeft  = cuRestrictedLeft[to_underlying(ChannelType::LUMA)];
  const CodingUnit *cuAbove = cuRestrictedAbove[to_underlying(ChannelType::LUMA)];

  ctxId = (cuLeft && cuLeft->affine) ? 1 : 0;
  ctxId += (cuAbove && cuAbove->affine) ? 1 : 0;

  if (CU::affineCtxInc(cu))
  {
    ctxId += 3;
  }

  return ctxId;
}

unsigned DeriveCtx::CtxBMMrgFlag(const CodingUnit &cu) const
{
  unsigned ctxId = 0;

  const CodingUnit *cuLeft  = cuRestrictedLeft[to_underlying(ChannelType::LUMA)];
  const CodingUnit *cuAbove = cuRestrictedAbove[to_underlying(ChannelType::LUMA)];

  ctxId = (cuLeft && (cuLeft->bmMergeFlag || (!cuLeft->mergeFlag && cuLeft->interDir == 3))) ? 1 : 0;
  ctxId += (cuAbove && (cuAbove->bmMergeFlag || (!cuAbove->mergeFlag && cuAbove->interDir == 3))) ? 1 : 0;

  return ctxId;
}

unsigned DeriveCtx::CtxSkipFlag(const CodingUnit &cu) const
{
  unsigned ctxId = 0;

  const CodingUnit *cuLeft  = cuRestrictedLeft[to_underlying(ChannelType::LUMA)];
  const CodingUnit *cuAbove = cuRestrictedAbove[to_underlying(ChannelType::LUMA)];

  ctxId = (cuLeft && cuLeft->skip) ? 1 : 0;
  ctxId += (cuAbove && cuAbove->skip) ? 1 : 0;

  return ctxId;
}

unsigned DeriveCtx::CtxSgpmFlag(const CodingUnit &cu) const
{
  unsigned ctxId = 0;

  const CodingUnit *cuLeft  = cuRestrictedLeft[to_underlying(ChannelType::LUMA)];
  const CodingUnit *cuAbove = cuRestrictedAbove[to_underlying(ChannelType::LUMA)];

  ctxId = (cuLeft && cuLeft->sgpm) ? 1 : 0;
  ctxId += (cuAbove && cuAbove->sgpm) ? 1 : 0;
  return ctxId;
}

unsigned DeriveCtx::CtxPredModeFlag(const CodingUnit &cu) const
{
  const CodingUnit *cuLeft  = cuRestrictedLeft[to_underlying(ChannelType::LUMA)];
  const CodingUnit *cuAbove = cuRestrictedAbove[to_underlying(ChannelType::LUMA)];

  unsigned ctxId = ((cuAbove && CU::isIntra(*cuAbove)) || (cuLeft && CU::isIntra(*cuLeft))) ? 1 : 0;

  return ctxId;
}

unsigned DeriveCtx::CtxIBCFlag(const CodingUnit &cu) const
{
  unsigned ctxId = 0;

  const CodingUnit *cuLeft  = cuRestrictedLeft[to_underlying(cu.chType)];
  const CodingUnit *cuAbove = cuRestrictedAbove[to_underlying(cu.chType)];

  ctxId += (cuLeft && CU::isIBC(*cuLeft)) ? 1 : 0;
  ctxId += (cuAbove && CU::isIBC(*cuAbove)) ? 1 : 0;

  return ctxId;
}

void MergeCtx::setGeoMmvdMergeInfo(CodingUnit &cu, int mergeIdx, int mmvdIdx) const
{
  bool extMMVD = cu.cs->picHeader->m_gpmMMVDTableFlag;
  CHECK(mergeIdx >= numValidMergeCand, "Merge candidate does not exist");
  CHECK(mmvdIdx >= (extMMVD ? GPM_EXT_MMVD_MAX_REFINE_NUM : GPM_MMVD_MAX_REFINE_NUM), "GPM MMVD index is invalid");
  CHECK(mmvdIdx < 0, "GPM MMVD index is invalid");
  CHECK(!cu.geoFlag || CU::isIBC(cu), "incorrect GPM setting")

  cu.regularMergeFlag = !(cu.ciipFlag || cu.geoFlag);
  cu.mergeFlag        = true;
  cu.mmvdMergeFlag    = false;
  int desiredDir      = interDirNeighbours[mergeIdx];

  if (interDirNeighbours[mergeIdx] == 3)
  {
    if (!cu.cs->slice->m_checkLdc)
    {
      desiredDir = (mergeIdx % 2) + 1;
    }
  }

  cu.interDir  = desiredDir;
  cu.imv       = 0;
  cu.mergeIdx  = mergeIdx;
  cu.mergeType = MergeType::DEFAULT_N;

  constexpr int mvShift           = MV_FRACTIONAL_BITS_DIFF;
  constexpr int refMvdCands[8]    = { 1 << mvShift,  2 << mvShift,  4 << mvShift,  8 << mvShift,
                                      16 << mvShift, 32 << mvShift, 64 << mvShift, 128 << mvShift };
  constexpr int refExtMvdCands[9] = { 1 << mvShift,  2 << mvShift,  4 << mvShift,  8 << mvShift, 12 << mvShift,
                                      16 << mvShift, 24 << mvShift, 32 << mvShift, 64 << mvShift };
  int           fPosStep          = (extMMVD ? (mmvdIdx >> 3) : (mmvdIdx >> 2));
  int           fPosPosition      = (extMMVD ? (mmvdIdx - (fPosStep << 3)) : (mmvdIdx - (fPosStep << 2)));
  int           offset            = (extMMVD ? refExtMvdCands[fPosStep] : refMvdCands[fPosStep]);
  Mv            mvOffset;

  if (fPosPosition == 0)
  {
    mvOffset = Mv(offset, 0);
  }
  else if (fPosPosition == 1)
  {
    mvOffset = Mv(-offset, 0);
  }
  else if (fPosPosition == 2)
  {
    mvOffset = Mv(0, offset);
  }
  else if (fPosPosition == 3)
  {
    mvOffset = Mv(0, -offset);
  }
  else if (fPosPosition == 4)
  {
    mvOffset = Mv(offset, offset);
  }
  else if (fPosPosition == 5)
  {
    mvOffset = Mv(offset, -offset);
  }
  else if (fPosPosition == 6)
  {
    mvOffset = Mv(-offset, offset);
  }
  else if (fPosPosition == 7)
  {
    mvOffset = Mv(-offset, -offset);
  }
  if (desiredDir == 3)
  {
    cu.refIdx[RPL0] = mvFieldNeighbours[mergeIdx][RPL0].refIdx;
    cu.refIdx[RPL1] = mvFieldNeighbours[mergeIdx][RPL1].refIdx;
  }
  else
  {
    int listTarget = desiredDir - 1;
    int listEmpty  = 1 - listTarget;

    cu.refIdx[RefPicList(listTarget)] = mvFieldNeighbours[mergeIdx][listTarget].refIdx;
    cu.refIdx[RefPicList(listEmpty)]  = -1;
  }

  if (cu.refIdx[RPL0] >= 0 && cu.refIdx[RPL1] >= 0)
  {
    Mv tempMv[2];

    const int refListIdx0 = cu.refIdx[RPL0];
    const int refListIdx1 = cu.refIdx[RPL1];

    const int poc0    = cu.cs->slice->getRefPOC(RPL0, refListIdx0);
    const int poc1    = cu.cs->slice->getRefPOC(RPL1, refListIdx1);
    const int currPoc = cu.cs->slice->m_poc;

    tempMv[0] = mvOffset;

    if ((poc0 - currPoc) == (poc1 - currPoc))
    {
      tempMv[1] = tempMv[0];
    }
    else if (abs(poc1 - currPoc) > abs(poc0 - currPoc))
    {
      const int scale = PU::getDistScaleFactor(currPoc, poc0, currPoc, poc1);
      tempMv[1]       = tempMv[0];

      const bool isL0RefLongTerm = cu.cs->slice->getRefPic(RPL0, refListIdx0)->m_longTerm;
      const bool isL1RefLongTerm = cu.cs->slice->getRefPic(RPL1, refListIdx1)->m_longTerm;

      if (isL0RefLongTerm || isL1RefLongTerm)
      {
        if ((poc1 - currPoc) * (poc0 - currPoc) > 0)
        {
          tempMv[0] = tempMv[1];
        }
        else
        {
          tempMv[0].set(-1 * tempMv[1].getHor(), -1 * tempMv[1].getVer());
        }
      }
      else
      {
        tempMv[0] = tempMv[1].getScaledMv(scale);
      }
    }
    else
    {
      const int  scale           = PU::getDistScaleFactor(currPoc, poc1, currPoc, poc0);
      const bool isL0RefLongTerm = cu.cs->slice->getRefPic(RPL0, refListIdx0)->m_longTerm;
      const bool isL1RefLongTerm = cu.cs->slice->getRefPic(RPL1, refListIdx1)->m_longTerm;
      if (isL0RefLongTerm || isL1RefLongTerm)
      {
        if ((poc1 - currPoc) * (poc0 - currPoc) > 0)
        {
          tempMv[1] = tempMv[0];
        }
        else
        {
          tempMv[1].set(-1 * tempMv[0].getHor(), -1 * tempMv[0].getVer());
        }
      }
      else
      {
        tempMv[1] = tempMv[0].getScaledMv(scale);
      }
    }

    cu.mv[RPL0] = mvFieldNeighbours[mergeIdx][RPL0].mv + tempMv[0];
    cu.mv[RPL1] = mvFieldNeighbours[mergeIdx][RPL1].mv + tempMv[1];
  }
  else
  {
    cu.mv[RPL0] = (cu.refIdx[RPL0] >= 0) ? mvFieldNeighbours[mergeIdx][RPL0].mv + mvOffset : Mv();
    cu.mv[RPL1] = (cu.refIdx[RPL1] >= 0) ? mvFieldNeighbours[mergeIdx][RPL1].mv + mvOffset : Mv();
  }

  cu.bdmvrRefine  = false;
  cu.mvd[RPL0]    = Mv();
  cu.mvd[RPL1]    = Mv();
  cu.mvpIdx[RPL0] = NOT_VALID;
  cu.mvpIdx[RPL1] = NOT_VALID;
  cu.mvpNum[RPL0] = NOT_VALID;
  cu.mvpNum[RPL1] = NOT_VALID;
  cu.bcwIdx       = (interDirNeighbours[mergeIdx] == 3) ? bcwIdx[mergeIdx] : BCW_DEFAULT;

  PU::restrictBiPredMergeCandsOne(cu);
  cu.mmvdEncOptMode = 0;
}

void DeriveCtx::setNeighbourCus(const CodingStructure &cs, const UnitArea &ua, const ChannelType ch)
{
  const Position &posLuma     = ua.lumaPos();
  const Position &pos         = isLuma(ch) ? posLuma : ua.chromaPos();
  const uint32_t  curSliceIdx = cs.slice->m_independentSliceIdx;
  const uint32_t  curTileIdx  = cs.pps->getTileIdx(posLuma);

  cuRestrictedLeft[to_underlying(ch)]  = cs.getCURestricted(pos.offset(-1, 0), pos, curSliceIdx, curTileIdx, ch);
  cuRestrictedAbove[to_underlying(ch)] = cs.getCURestricted(pos.offset(0, -1), pos, curSliceIdx, curTileIdx, ch);
}

unsigned DeriveCtx::CtxMipFlag(const CodingUnit &cu) const
{
  unsigned ctxId = 0;

  const CodingUnit *cuLeft  = cuRestrictedLeft[to_underlying(ChannelType::LUMA)];
  const CodingUnit *cuAbove = cuRestrictedAbove[to_underlying(ChannelType::LUMA)];

  ctxId = (cuLeft && cuLeft->mipFlag) ? 1 : 0;
  ctxId += (cuAbove && cuAbove->mipFlag) ? 1 : 0;

  ctxId = (cu.lwidth() > 2 * cu.lheight() || cu.lheight() > 2 * cu.lwidth()) ? 3 : ctxId;

  return ctxId;
}

unsigned DeriveCtx::CtxDimdFlag(const CodingUnit &cu) const
{
  unsigned ctxId = 0;

  const CodingUnit *cuLeft  = cuRestrictedLeft[to_underlying(ChannelType::LUMA)];
  const CodingUnit *cuAbove = cuRestrictedAbove[to_underlying(ChannelType::LUMA)];

  ctxId = (cuLeft && cuLeft->dimdFlag) ? 1 : 0;
  ctxId += (cuAbove && cuAbove->dimdFlag) ? 1 : 0;

  return ctxId;
}

unsigned DeriveCtx::CtxTimdFlag(const CodingUnit &cu) const
{
  unsigned ctxId = 0;

  const CodingUnit *cuLeft  = cuRestrictedLeft[to_underlying(ChannelType::LUMA)];
  const CodingUnit *cuAbove = cuRestrictedAbove[to_underlying(ChannelType::LUMA)];

  ctxId = (cuLeft && cuLeft->timdFlag) ? 1 : 0;
  ctxId += (cuAbove && cuAbove->timdFlag) ? 1 : 0;

  return ctxId;
}

unsigned DeriveCtx::CtxPltCopyFlag(const unsigned prevRunType, const unsigned dist)
{
  uint8_t *ucCtxLut = (prevRunType == PLT_RUN_INDEX) ? g_paletteRunLeftLut : g_paletteRunTopLut;
  if (dist <= RUN_IDX_THRE)
  {
    return ucCtxLut[dist];
  }
  else
  {
    return ucCtxLut[RUN_IDX_THRE];
  }
}
