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

/** \file     ContextModelling.h
 *  \brief    Classes providing probability descriptions and contexts (header)
 */

#ifndef __CONTEXTMODELLING__
#define __CONTEXTMODELLING__

#include "Rom.h"
#include "CommonDef.h"
#include "Contexts.h"
#include "Slice.h"
#include "Unit.h"
#include "UnitPartitioner.h"
#include "CodingStructure.h"
#include "TsFixedPrediction.h"
#if JVET_BJUT_TS_FIXED_PREDICTOR
#include "TsR4Prediction.h"
#include "TsR5Prediction.h"
#include "TsR6Prediction.h"
#include "TsR36Exact.h"
#include "TsRateCost.h"
#include "TsR8Prediction.h"
#include "TsR9Prediction.h"
#include "TsR10Prediction.h"
#include "TsR11Prediction.h"
#include "TsR12Prediction.h"
#include "TsR13Prediction.h"
#include "TsR14Prediction.h"
#include "TsMultiMapping.h"
#endif

#include <bitset>

struct CoeffCodingContext
{
public:
  static const int prefixCtx[9];

  CoeffCodingContext(const TransformUnit &tu, CompID component, bool signHide, const BdpcmMode bdpcm);

public:
  void initSubblock(int SubsetId, bool sigGroupFlag = false);

public:
  void resetSigGroup() { m_sigCoeffGroupFlag.reset(m_subSetPos); }
  void setSigGroup() { m_sigCoeffGroupFlag.set(m_subSetPos); }
  bool noneSigGroup() { return m_sigCoeffGroupFlag.none(); }
  int  lastSubSet() { return (maxNumCoeff() - 1) >> log2CGSize(); }
  bool isLastSubSet() { return lastSubSet() == m_subSetId; }
  bool only1stSigGroup() { return m_sigCoeffGroupFlag.count() - m_sigCoeffGroupFlag[lastSubSet()] == 0; }
  void setScanPosLast(int posLast) { m_scanPosLast = posLast; }

  const Size &getSignPredArea() { return m_signPredArea; }
  bool        isSignPredCG()
  {
    return ((m_subSetPosX << m_log2CGWidth) < m_signPredArea.width &&
            (m_subSetPosY << m_log2CGHeight) < m_signPredArea.height);
  }
  uint32_t &numSignsPredArea() { return m_numSignsPredArea; }

  static inline bool getSwitchCondition(const CodingUnit &cu, ChannelType channelType)
  {
    bool condition = cu.predMode == MODE_INTRA && cu.slice->m_eSliceType != I_SLICE;
    //&& ( ( isLuma(channelType) && !cu.tmpFlag) || ( isChroma(channelType) && cu.intraDir[ChannelType::CHROMA] !=
    // DBV_CHROMA_IDX));

    CHECK(cu.slice->m_sps->m_dualITree && cu.slice->m_eSliceType == I_SLICE && channelType != cu.chType,
          "not supported");
    // int tmpMaxSize = cu.cs->sps->getIntraTMPMaxSize();
    condition = condition || (cu.predMode == MODE_IBC && isLuma(channelType) && cu.slice->m_eSliceType == I_SLICE);
    //|| (cu.predMode == MODE_INTRA &&
    //   ((isLuma(channelType) && cu.tmpFlag && !cu.bdpcmMode && !cu.dimd && cu.lwidth() <= tmpMaxSize && cu.lheight()
    //   <= tmpMaxSize)
    //   || (isChroma(channelType) && cu.intraDir[ChannelType::CHROMA] == DBV_CHROMA_IDX)) && cu.slice->m_eSliceType ==
    //   I_SLICE);
    return condition;
  }

public:
  CompID   compID() const { return m_compID; }
  int      subSetId() const { return m_subSetId; }
  int      subSetPos() const { return m_subSetPos; }
  int      cgPosY() const { return m_subSetPosY; }
  int      cgPosX() const { return m_subSetPosX; }
  int      nstIdx() const { return m_nstIdx; }
  unsigned width() const { return m_width; }
  unsigned height() const { return m_height; }
  unsigned log2CGWidth() const { return m_log2CGWidth; }
  unsigned log2CGHeight() const { return m_log2CGHeight; }
  unsigned log2CGSize() const { return m_log2CGSize; }
  bool     extPrec() const { return m_extendedPrecision; }
  int      maxLog2TrDRange() const { return m_maxLog2TrDynamicRange; }
  unsigned maxNumCoeff() const { return m_maxNumCoeff; }
  int      scanPosLast() const { return m_scanPosLast; }
  int      minSubPos() const { return m_minSubPos; }
  int      maxSubPos() const { return m_maxSubPos; }
  bool     isLast() const { return ((m_scanPosLast >> m_log2CGSize) == m_subSetId); }
  bool     isNotFirst() const { return (m_subSetId != 0); }
  bool     isSigGroup(int scanPosCG) const { return m_sigCoeffGroupFlag[m_scanCG[scanPosCG].idx]; }
  bool     isSigGroup() const { return m_sigCoeffGroupFlag[m_subSetPos]; }
  bool     signHiding() const { return m_signHiding; }
  bool     hideSign(int posFirst, int posLast) const { return (m_signHiding && (posLast - posFirst >= SBH_THRESHOLD)); }
  unsigned blockPos(int scanPos) const { return m_scan[scanPos].idx; }
  unsigned posX(int scanPos) const { return m_scan[scanPos].x; }
  unsigned posY(int scanPos) const { return m_scan[scanPos].y; }
  unsigned maxLastPosX() const { return m_maxLastPosX; }
  unsigned maxLastPosY() const { return m_maxLastPosY; }
  unsigned lastXCtxId(unsigned posLastX) const { return m_CtxSetLastX(m_lastOffsetX + (posLastX >> m_lastShiftX)); }
  unsigned lastYCtxId(unsigned posLastY) const { return m_CtxSetLastY(m_lastOffsetY + (posLastY >> m_lastShiftY)); }
  unsigned sigGroupCtxId(bool ts = false) const
  {
    return (m_switchCondition ? (ts ? m_sigGroupCtxIdTSSwitch : m_sigGroupCtxIdSwitch)
                              : (ts ? m_sigGroupCtxIdTS : m_sigGroupCtxId));
  }
  BdpcmMode bdpcm() const { return m_bdpcm; }

  TCoeff minCoeff() const { return m_minCoeff; }
  TCoeff maxCoeff() const { return m_maxCoeff; }

  unsigned sigCtxIdAbs(int scanPos, const TCoeff *coeff, const int state)
  {
    const uint32_t posY   = m_scan[scanPos].y;
    const uint32_t posX   = m_scan[scanPos].x;
    const TCoeff  *pData  = coeff + posX + posY * m_width;
    const int      diag   = posX + posY;
    int            numPos = 0;
    TCoeff         sumAbs = 0;
#define UPDATE(x)                               \
  {                                             \
    TCoeff a = abs(x);                          \
    sumAbs += std::min(GTN_LEVEL + (a & 1), a); \
    numPos += int(!!a);                         \
  }
    if (m_nstIdx)
    {
      const int mpos = std::min<int>(scanPos + 5, scanPosLast());
      for (int spos = scanPos + 1; spos <= mpos; spos++)
      {
        UPDATE(coeff[blockPos(spos)]);
      }
    }
    else
    {
      if (posX < m_width - 1)
      {
        UPDATE(pData[1]);
        if (posX < m_width - 2)
        {
          UPDATE(pData[2]);
        }
        if (posY < m_height - 1)
        {
          UPDATE(pData[m_width + 1]);
        }
      }
      if (posY < m_height - 1)
      {
        UPDATE(pData[m_width]);
        if (posY < m_height - 2)
        {
          UPDATE(pData[m_width << 1]);
        }
      }
    }
#undef UPDATE

    int ctxOfs = int(std::min<TCoeff>((sumAbs + 1) >> 1, NSIGCTX - 1)) + (diag < 2 ? NSIGCTX : 0);

    if (isLuma(m_chType))
    {
      ctxOfs += diag < 5 ? NSIGCTX : 0;
    }

    m_tmplCpDiag = diag;
    m_tmplCpSum1 = sumAbs - numPos;
    return m_sigFlagCtxSet[state & 3](ctxOfs);
  }

  uint8_t ctxOffsetAbs()
  {
    int offset = 0;
    if (m_tmplCpDiag != -1)
    {
      offset = int(std::min<TCoeff>(m_tmplCpSum1, NGTXCTX - 1)) + 1;
      offset += (!m_tmplCpDiag        ? (isLuma(m_chType) ? NGTXCTX * 3 : NGTXCTX)
                   : isLuma(m_chType) ? m_tmplCpDiag < 3 ? NGTXCTX * 2 : (m_tmplCpDiag < 10 ? NGTXCTX : 0)
                                      : 0);
    }
    return uint8_t(offset);
  }

  unsigned greaterXCtxIdAbs(int k, uint8_t offset) const
  {
    static const uint8_t ctxMapping[GTN + 1] = {
      0 /*unused*/, 1, 2, 0, 3, 3, 3, 3
    };   // could reorder ctx init arrays instead
    return m_gtxFlagCtxSet[ctxMapping[k]](offset);
  }

  unsigned templateAbsSum(int scanPos, const TCoeff *coeff, int baseLevel)
  {
    const uint32_t posY  = m_scan[scanPos].y;
    const uint32_t posX  = m_scan[scanPos].x;
    const TCoeff  *pData = coeff + posX + posY * m_width;
    TCoeff         sum   = 0;
    if (m_nstIdx)
    {
      const int mpos = std::min<int>(scanPos + 5, scanPosLast());
      for (int spos = scanPos + 1; spos <= mpos; spos++)
      {
        sum += abs(coeff[blockPos(spos)]);
      }
    }
    else
    {
      if (posX < m_width - 1)
      {
        sum += abs(pData[1]);
        if (posX < m_width - 2)
        {
          sum += abs(pData[2]);
        }
        else
        {
          sum += m_histValue;
        }
        if (posY < m_height - 1)
        {
          sum += abs(pData[m_width + 1]);
        }
        else
        {
          sum += m_histValue;
        }
      }
      else
      {
        sum += 2 * m_histValue;
      }

      if (posY < m_height - 1)
      {
        sum += abs(pData[m_width]);
        if (posY < m_height - 2)
        {
          sum += abs(pData[m_width << 1]);
        }
        else
        {
          sum += m_histValue;
        }
      }
      else
      {
        sum += m_histValue;
      }
    }
    return unsigned(std::max<TCoeff>(std::min<TCoeff>(sum - 5 * baseLevel, 31), 0));
  }

  unsigned templateAbsSumGTN(int scanPos, const TCoeff *coeff)
  {
    const uint32_t posY  = m_scan[scanPos].y;
    const uint32_t posX  = m_scan[scanPos].x;
    const TCoeff  *pData = coeff + posX + posY * m_width;
    TCoeff         sum   = 0;
    TCoeff         c     = 0;

    if (m_nstIdx)
    {
      const int mpos = std::min<int>(scanPos + 5, scanPosLast());
      for (int spos = scanPos + 1; spos <= mpos; spos++)
      {
        c = abs(coeff[blockPos(spos)]);
        sum += (c - (TCoeff) !!c);
      }
    }
    else
    {
      if (posX < m_width - 1)
      {
        c = abs(pData[1]);
        sum += (c - (TCoeff) !!c);
        if (posX < m_width - 2)
        {
          c = abs(pData[2]);
          sum += (c - (TCoeff) !!c);
        }
        if (posY < m_height - 1)
        {
          c = abs(pData[m_width + 1]);
          sum += (c - (TCoeff) !!c);
        }
      }
      if (posY < m_height - 1)
      {
        c = abs(pData[m_width]);
        sum += (c - (TCoeff) !!c);
        if (posY < m_height - 2)
        {
          c = abs(pData[m_width << 1]);
          sum += (c - (TCoeff) !!c);
        }
      }
    }
    return unsigned(std::max<TCoeff>(std::min<TCoeff>(sum, GTN_MAXSUM - 1), 0));
  }

  void updateRiceStat(unsigned &riceStat, TCoeff rem, int remainderFlag)
  {
    if (remainderFlag)
    {
      riceStat = (riceStat + floorLog2((uint32_t)rem) + 2) >> 1;
    }
    else
    {
      riceStat = (riceStat + floorLog2((uint32_t)rem)) >> 1;
    }
  }

  static unsigned templateAbsCompare(TCoeff sum)
  {
    for (int rangeIdx = 0; rangeIdx < g_riceThreshold.size(); rangeIdx++)
    {
      if (sum < g_riceThreshold[rangeIdx])
      {
        return g_riceShift[rangeIdx];
      }
    }

    return g_riceShift[g_riceThreshold.size()];
  }

  unsigned templateAbsSumExt(int scanPos, const TCoeff *coeff, int baseLevel)
  {
    unsigned       riceParam;
    const uint32_t posY = m_scan[scanPos].y;
    const uint32_t posX = m_scan[scanPos].x;
    const TCoeff  *data = coeff + posX + posY * m_width;
    TCoeff         sum  = 0;
    if (m_nstIdx)
    {
      const int mpos = std::min<int>(scanPos + 5, scanPosLast());
      for (int spos = scanPos + 1; spos <= mpos; spos++)
      {
        sum += abs(coeff[blockPos(spos)]);
      }
    }
    else
    {
      if (posX < m_width - 1)
      {
        sum += abs(data[1]);
        if (posX < m_width - 2)
        {
          sum += abs(data[2]);
        }
        else
        {
          sum += m_histValue;
        }

        if (posY < m_height - 1)
        {
          sum += abs(data[m_width + 1]);
        }
        else
        {
          sum += m_histValue;
        }
      }
      else
      {
        sum += 2 * m_histValue;
      }
      if (posY < m_height - 1)
      {
        sum += abs(data[m_width]);
        if (posY < m_height - 2)
        {
          sum += abs(data[m_width << 1]);
        }
        else
        {
          sum += m_histValue;
        }
      }
      else
      {
        sum += m_histValue;
      }
    }

    const int currentShift = templateAbsCompare(sum);
    sum                    = sum >> currentShift;
    if (baseLevel == 0)
    {
      riceParam = unsigned(std::min<TCoeff>(sum, 31));
    }
    else
    {
      riceParam = unsigned(std::max<TCoeff>(std::min<TCoeff>(sum - baseLevel, 31), 0));
    }

    riceParam = g_goRiceParsCoeff[riceParam] + currentShift;

    return riceParam;
  }

  unsigned (CoeffCodingContext::*deriveRiceRRC)(int scanPos, const TCoeff *coeff, int baseLevel);

  unsigned deriveRice(int scanPos, const TCoeff *coeff, int baseLevel)
  {
    unsigned sumAbs    = templateAbsSum(scanPos, coeff, baseLevel);
    unsigned riceParam = g_goRiceParsCoeff[sumAbs];
    return riceParam;
  }

  unsigned deriveRiceExt(int scanPos, const TCoeff *coeff, int baseLevel)
  {
    unsigned riceParam = templateAbsSumExt(scanPos, coeff, baseLevel);
    return riceParam;
  }

  unsigned deriveRiceGTN(int scanPos, const TCoeff *coeff)
  {
    unsigned sumAbs    = templateAbsSumGTN(scanPos, coeff);
    unsigned riceParam = g_goRiceParsCoeffGTN[sumAbs];
    return riceParam;
  }

  unsigned sigCtxIdAbsTS(int scanPos, const TCoeff *coeff)
  {
    const uint32_t posY   = m_scan[scanPos].y;
    const uint32_t posX   = m_scan[scanPos].x;
    const TCoeff  *posC   = coeff + posX + posY * m_width;
    int            numPos = 0;
#define UPDATE(x)       \
  {                     \
    TCoeff a = abs(x);  \
    numPos += int(!!a); \
  }
    if (posX > 0)
    {
      UPDATE(posC[-1]);
    }
    if (posY > 0)
    {
      UPDATE(posC[-(int)m_width]);
    }
#undef UPDATE

    return m_tsSigFlagCtxSet(numPos);
  }

  unsigned parityCtxIdAbsTS() const { return m_tsParFlagCtxSet(0); }
  unsigned greaterXCtxIdAbsTS(uint8_t offset) const { return m_tsGtxFlagCtxSet(offset); }

  unsigned lrg1CtxIdAbsTS(int scanPos, const TCoeff *coeff, const BdpcmMode bdpcm, bool promoteSingle = false)
  {
    const uint32_t posY = m_scan[scanPos].y;
    const uint32_t posX = m_scan[scanPos].x;
    const TCoeff  *posC = coeff + posX + posY * m_width;

    int numPos = 0;
#define UPDATE(x)       \
  {                     \
    TCoeff a = abs(x);  \
    numPos += int(!!a); \
  }

    if (bdpcm != BdpcmMode::NONE)
    {
      numPos = 3;
    }
    else
    {
      if (posX > 0)
      {
        UPDATE(posC[-1]);
      }
      if (posY > 0)
      {
        UPDATE(posC[-(int)m_width]);
      }
    }

#undef UPDATE
    // The seven reachable (nonzero count, prefix class) cells use slots
    // 0,1,2,2,2,2,2. Slot 3 is reserved for BDPCM.
    return m_tsLrg1FlagCtxSet(promoteSingle && numPos == 1 ? 2 : numPos);
  }

  unsigned signCtxIdAbsTS(int scanPos, const TCoeff *coeff, const BdpcmMode bdpcm)
  {
    const uint32_t posY  = m_scan[scanPos].y;
    const uint32_t posX  = m_scan[scanPos].x;
    const TCoeff  *pData = coeff + posX + posY * m_width;

    int      rightSign = 0, belowSign = 0;
    unsigned signCtx = 0;

    if (posX > 0)
    {
      rightSign = sgn(pData[-1]);
    }
    if (posY > 0)
    {
      belowSign = sgn(pData[-(int)m_width]);
    }

    if ((rightSign == 0 && belowSign == 0) || ((rightSign * belowSign) < 0))
    {
      signCtx = 0;
    }
    else if (rightSign >= 0 && belowSign >= 0)
    {
      signCtx = 1;
    }
    else
    {
      signCtx = 2;
    }
    if (bdpcm != BdpcmMode::NONE)
    {
      signCtx += 3;
    }
    return m_tsSignFlagCtxSet(signCtx);
  }

  void neighTS(int &rightPixel, int &belowPixel, int scanPos, const TCoeff *coeff)
  {
    const uint32_t posY = m_scan[scanPos].y;
    const uint32_t posX = m_scan[scanPos].x;
    const TCoeff  *data = coeff + posX + posY * m_width;

    rightPixel = belowPixel = 0;

    if (posX > 0)
    {
      rightPixel = int(data[-1]);
    }
    if (posY > 0)
    {
      belowPixel = int(data[-(int)m_width]);
    }
  }

  int magnitudePredictorTS(int scanPos, const TCoeff *coeff) const
  {
#if JVET_BJUT_TS_FIXED_PREDICTOR
    const int mode = TsFixedPrediction::selectedMode(TsFixedPrediction::mode(), m_tsQp, m_tsState,
                                                    m_tsRecentMargin, m_compID == COMP_Y);
    return magnitudePredictorModeTS(mode, scanPos, coeff);
#else
    return -1;
#endif
  }

  TsFixedPrediction::MagnitudeAction magnitudeActionTS(int scanPos, const TCoeff *coeff) const
  {
#if JVET_BJUT_TS_FIXED_PREDICTOR
    if (TsFixedPrediction::r17(TsFixedPrediction::mode()))
      return {magnitudePredictorModeTS(1, scanPos, coeff), 0};
    if (TsFixedPrediction::r16(TsFixedPrediction::mode()))
      return r16ActionTS(TsFixedPrediction::mode(), scanPos, coeff);
#if JVET_BJUT_TS_R36_EXACT_OPT
    const int localMode=TsFixedPrediction::mode();
    if(TsFixedPrediction::r3Local(localMode) || TsFixedPrediction::r6(localMode))
      return {magnitudePredictorModeTS(localMode,scanPos,coeff),0};
#endif
    if (TsFixedPrediction::r12(TsFixedPrediction::mode()) && m_bdpcm == BdpcmMode::NONE)
      return r12ActionTS(TsFixedPrediction::r12PublicMode(TsFixedPrediction::mode()),scanPos,coeff);
    if (TsFixedPrediction::r11(TsFixedPrediction::mode()) && m_bdpcm == BdpcmMode::NONE)
      return r11PredictionTS(TsFixedPrediction::r11PublicMode(TsFixedPrediction::mode()),scanPos,coeff).action();
    if (TsFixedPrediction::r10(TsFixedPrediction::mode()) && m_bdpcm == BdpcmMode::NONE)
      return r10PredictionTS(TsFixedPrediction::r10PublicMode(TsFixedPrediction::mode()),scanPos,coeff).action();
    if (TsFixedPrediction::r9(TsFixedPrediction::mode()) && m_bdpcm == BdpcmMode::NONE)
      return r9PredictionTS(TsFixedPrediction::r9PublicMode(TsFixedPrediction::mode()),scanPos,coeff).action;
#endif
    return {magnitudePredictorTS(scanPos,coeff),0};
  }

#if JVET_BJUT_TS_FIXED_PREDICTOR
  TsFixedPrediction::MagnitudeAction r16ActionTS(int policy, int scanPos, const TCoeff *coeff, bool quantTrial = false) const
  {
    if (!m_tsR16Active || (quantTrial ? policy == TsFixedPrediction::r16SyntaxOnly
                                      : policy == TsFixedPrediction::r16QuantOnly)) { return {-1, 0}; }
    if (policy == TsFixedPrediction::r16MinimaxSparseMin)
      return {r8PredictionTS(17, scanPos, coeff, true).predictor, 0};
    if (policy == TsFixedPrediction::r16PpsMinimaxReject)
      return {r8PredictorOnlyTS(m_tsR16UseReject ? 11 : 17, scanPos, coeff), 0};
    const auto &point = m_scan[scanPos];
    const TCoeff *here = coeff + point.idx;
    const int stride = int(m_width);
    const int left = point.x ? std::abs(here[-1]) : 0;
    const int up = point.y ? std::abs(here[-stride]) : 0;
    if (left == up) { return {left, 0}; }
    const int diagonal = point.x && point.y ? std::abs(here[-stride - 1]) : 0;
    const int upper = std::max(left, up);
    const int median = std::clamp(diagonal, std::min(left, up), upper);
    // If the robust prediction maps 1 to itself, try the less reliable maximum in slot 2.
    if (policy == TsFixedPrediction::r16Rank2 && median <= 1 && upper > 2) { return {upper, 1}; }
    if (policy != TsFixedPrediction::r16Axial || median == upper) { return {median, 0}; }
    const int left2 = point.x >= 2 ? std::abs(here[-2]) : 0;
    const int up2 = point.y >= 2 ? std::abs(here[-2 * stride]) : 0;
    return {std::max({ median, std::min(left, left2), std::min(up, up2) }), 0};
  }
  // Physical L/U/D/LL/UU slots, not a compacted nonzero list. The native grouped
  // TS scan makes every in-bounds slot causal; no current/future level is read.
  unsigned r13SupportTS(int scanPos,const TCoeff *coeff,int (&h)[5]) const
  {
    const auto &point=m_scan[scanPos];
    const int pos=point.idx,x=point.x,y=point.y;
    const auto magnitude=[&](int offset) {
      const int64_t value=coeff[pos+offset];
      const uint64_t a=value<0 ? uint64_t(-(value+1))+1 : uint64_t(value);
      CHECK(a>uint64_t(std::numeric_limits<int>::max()),"R13 support exceeds integer magnitude range");
      return int(a);
    };
    h[0]=x?magnitude(-1):0; h[1]=y?magnitude(-int(m_width)):0;
    h[2]=x && y?magnitude(-1-int(m_width)):0;
    h[3]=x>=2?magnitude(-2):0; h[4]=y>=2?magnitude(-2*int(m_width)):0;
    return unsigned(x>0) | (unsigned(y>0)<<1) | (unsigned(x>0 && y>0)<<2) |
           (unsigned(x>=2)<<3) | (unsigned(y>=2)<<4);
  }
  bool tsR15Active() const { return m_tsR15Mode!=0; }
  // Fix this action BEFORE writing/testing the current RDOQ level. Only
  // finalized causal neighbours are input; the returned action is immutable.
  TsMultiMapping::Action prepareTsR15(int scanPos,const TCoeff *coeff) const
  {
    CHECK(!tsR15Active(),"R15 preparation on a non-target path");
    int h[5]; r13SupportTS(scanPos,coeff,h);
    return TsMultiMapping::select({{h[0],h[1],h[2],h[3],h[4]}},
      TsMultiMapping::publicMethod(m_tsR15Mode),m_tsRice,m_maxLog2TrDynamicRange,
      TsMultiMapping::Engine::PREFIX).action;
  }
  // R14 is coefficient-causal, unlike the older finish-CG history. Preparation
  // is const; ONLY the explicit commit advances this trial's TU-local state.
  bool tsR14Active() const { return m_tsR14Active; }
  int tsR14State() const { return m_tsR14State; }
  int tsR14CGEntryState() const { return m_tsR14EntryState; }
  const TsFixedPrediction::R14Config &tsR14Config() const { return m_tsR14Config; }
  void restoreTsR14State(int state)
  {
    (void)TsFixedPrediction::r14Output(m_tsR14Config,state);
    m_tsR14State=state;
  }
  TsFixedPrediction::R14Decision prepareTsR14(int scanPos,const TCoeff *coeff) const
  {
    CHECK(!m_tsR14Active,"R14 preparation on a non-target path");
    int h[5]; r13SupportTS(scanPos,coeff,h);
    return TsFixedPrediction::r14Prepare(m_tsR14Config,m_tsR14State,h,m_tsRice,m_maxLog2TrDynamicRange);
  }
  TsFixedPrediction::R14Update commitTsR14(const TsFixedPrediction::R14Decision &decision,int magnitude)
  {
    CHECK(!m_tsR14Active,"R14 commit on a non-target path");
    const auto update=TsFixedPrediction::r14Commit(m_tsR14Config,m_tsR14State,decision,magnitude,m_tsRice,m_maxLog2TrDynamicRange);
    m_tsR14State=update.state;
    return update;
  }
  void beginTsR14CG()
  {
    if(!m_tsR14Config.publicMode) { return; }
    m_tsR14EntryState=m_tsR14State;
    m_tsR14Pass1=m_tsR14Pass2=-1;
  }
  void finishTsR14SyntaxCG(int pass1,int pass2)
  {
    if(!m_tsR14Config.publicMode) { return; }
    m_tsR14Pass1=pass1; m_tsR14Pass2=pass2;
  }
  void reportTsR14TrialCG(int trialState,bool zeroed);
  // Called only at real TS syntax entry, where remRegBins is initialized.
  // This is observation state, not predictor history or a CABAC probability copy.
  void beginTsR13CGObservation()
  {
    const auto &o=TsFixedPrediction::r13Observation();
    if((o.stats || o.trace) && (o.poc<0 || o.poc==m_tsPoc)) { m_tsR13EntryBins=remRegBins; }
  }
  TsFixedPrediction::R9Decision r9PredictionTS(int publicMode,int scanPos,const TCoeff *coeff) const;
  void r9SupportTS(int scanPos,const TCoeff *coeff,int (&a)[5],int (&positions)[5]) const;
  TsFixedPrediction::R10Actions tsLocalExperts(int mode,int scanPos,const int (&h)[5]) const;
  TsFixedPrediction::R10Decision r10PredictionTS(int publicMode,int scanPos,const TCoeff *coeff) const;
  TsFixedPrediction::R11Targets r11TargetsTS(int scope,int scanPos,const TCoeff *coeff) const;
  TsFixedPrediction::R11Decision r11PredictionTS(int publicMode,int scanPos,const TCoeff *coeff) const;
  TsFixedPrediction::R12Decision r12PredictionTS(int publicMode,int scanPos,const TCoeff *coeff) const;
  TsFixedPrediction::MagnitudeAction r12ActionTS(int publicMode,int scanPos,const TCoeff *coeff) const;
  void freezeTsRateContext(const Ctx &ctx)
  {
    // Also permits native low-budget tests. This is the actual CG0 entry
    // budget; subsequent history comes exclusively from final-q replay.
    if ((TsFixedPrediction::r8PublicMode(TsFixedPrediction::mode()) == 22 || TsFixedPrediction::r9(TsFixedPrediction::mode()) || TsFixedPrediction::r10(TsFixedPrediction::mode())) && m_subSetId == 0)
      m_tsHistoryBins = remRegBins;
    if(m_subSetId==0) { m_tsR11HistoryBins=remRegBins; m_tsR12HistoryBins=remRegBins; }
    const auto &bits = ctx.getFracBitsAcess();
    for (int k = 0; k < 3; ++k)
    {
      auto &t = m_tsRateSnapshot.byDirectNonzero[k];
      t.gt1 = bits.getFracBitsArray(m_tsLrg1FlagCtxSet(k));
      t.parity = bits.getFracBitsArray(parityCtxIdAbsTS());
      for (int j = 0; j < 4; ++j) { t.gt[j] = bits.getFracBitsArray(greaterXCtxIdAbsTS(j + 1)); }
    }
    m_tsRateSnapshot.ready = true;
    // Copying a context copies its snapshot and cache together. Every new
    // snapshot discards the cache; q edits are detected by full support keys.
    m_tsExpertCache.clear();
  }
  const TsFixedPrediction::RateTable &tsRateTable(int directNonzero) const
  {
    CHECK(!m_tsRateSnapshot.ready || directNonzero < 0 || directNonzero > 2, "Uninitialized TS rate snapshot");
    return m_tsRateSnapshot.byDirectNonzero[directNonzero];
  }
  TsFixedPrediction::RateDecision ratePredictionTS(int scanPos, const TCoeff *coeff, bool integer = false) const
  {
    const int pos = blockPos(scanPos), x = pos % m_width, y = pos / m_width;
    const auto read = [&](int dx, int dy) { return x + dx < 0 || y + dy < 0 ? 0 : std::abs(int(coeff[pos + dx + dy * m_width])); };
    const int a[] = {read(-1,0), read(0,-1), read(-1,-1), read(-2,0), read(0,-2)};
    int nz[5], n = 0;
    for (int v : a) { if (v) { nz[n++] = v; } }
    const auto cost = [&](int level) -> int64_t {
      if (integer) { return int64_t(TsFixedPrediction::syntaxCost(level, m_tsRice, m_maxLog2TrDynamicRange)) << SCALE_BITS; }
      return tsRateTable((a[0] != 0) + (a[1] != 0)).cost(level, m_tsRice, m_maxLog2TrDynamicRange);
    };
    return TsFixedPrediction::rateDecision(std::max(a[0],a[1]), nz, n, cost);
  }
  int r8PredictorOnlyTS(int publicMode, int scanPos, const TCoeff *coeff) const
  {
#if JVET_BJUT_TS_R8_PAIR_EXACT_OPT
    if (publicMode == 11 || publicMode == 17)
    {
      int hood[5];
      r13SupportTS(scanPos, coeff, hood);
      const auto cost = [&](int a) {
        return tsRateTable(int(hood[0] != 0) + int(hood[1] != 0)).cost(a, m_tsRice, m_maxLog2TrDynamicRange);
      };
      const int p = TsFixedPrediction::r8PairPredictor(publicMode, hood, 1 << m_maxLog2TrDynamicRange, cost);
      if (p >= 0) { return p; }
    }
#endif
    return r8PredictionTS(publicMode, scanPos, coeff).predictor;
  }
  TsFixedPrediction::R8Decision r8PredictionTS(int publicMode, int scanPos, const TCoeff *coeff,
                                               bool sparseAxialMin = false) const
  {
    const int pos = blockPos(scanPos), x = pos % m_width, y = pos / m_width;
    const auto read = [&](int dx, int dy) { return x + dx < 0 || y + dy < 0 ? 0 : std::abs(int(coeff[pos + dx + dy * m_width])); };
    const int a[] = {read(-1,0), read(0,-1), read(-1,-1), read(-2,0), read(0,-2)};
    const auto fractional = [&](int level) -> int64_t {
      const auto &t = tsRateTable((a[0] != 0) + (a[1] != 0));
      const auto cf10 = t.cost(level, m_tsRice, m_maxLog2TrDynamicRange);
      if (publicMode != 21 && publicMode != 22) { return cf10; }
      const auto cf2 = t.cost(level, m_tsRice, m_maxLog2TrDynamicRange, 2);
      return publicMode == 21 ? cf10 + cf2 : m_tsPath10 * cf10 + m_tsPath2 * cf2;
    };
    const auto integer = [&](int level) { return int64_t(TsFixedPrediction::syntaxCost(level, m_tsRice, m_maxLog2TrDynamicRange)) << SCALE_BITS; };
    // Negative legal levels may have magnitude 2^range (e.g. -32768).
    // R8-3 and R8-17 share the sparse fallback. Only two nonzero axial
    // observations select between their min and max, without consulting a cost.
    const int decisionMode = sparseAxialMin && a[0] && a[1] && !a[2] && !a[3] && !a[4] ? 3 : publicMode;
    return TsFixedPrediction::r8Decision(decisionMode, a, 1 << m_maxLog2TrDynamicRange, fractional, integer);
  }
  TsFixedPrediction::R6Result r6PredictionTS(int mode, int scanPos, const TCoeff *coeff) const
  {
    const int pos = blockPos(scanPos), x = pos % m_width, y = pos / m_width;
    const auto read = [&](int xx, int yy) { return xx < 0 || yy < 0 ? 0 : int(coeff[xx + yy * m_width]); };
    return TsFixedPrediction::r6Predict(mode, read, x, y, m_tsRice, m_maxLog2TrDynamicRange);
  }
  TsFixedPrediction::R5Result r5PredictionTS(int mode, int scanPos, const TCoeff *coeff) const
  {
    const int pos = blockPos(scanPos), x = pos % m_width, y = pos / m_width;
    const auto read = [&](int xx, int yy) { return xx < 0 || yy < 0 ? 0 : int(coeff[xx + yy * m_width]); };
    return TsFixedPrediction::r5Predict(mode, read, x, y, m_tsRice, m_maxLog2TrDynamicRange);
  }
  TsFixedPrediction::R4Result r4PredictionTS(int mode, int scanPos, const TCoeff *coeff,
                                            const TsFixedPrediction::R4SignView *signs = nullptr) const
  {
    const int pos = blockPos(scanPos), x = pos % m_width, y = pos / m_width;
    const auto read = [&](int xx, int yy) {
      if (xx < 0 || yy < 0) { return 0; }
      const int index = xx + yy * m_width;
      return signs ? signs->at(index) : int(coeff[index]);
    };
    return TsFixedPrediction::r4Predict(mode, read, x, y, m_tsRice, m_maxLog2TrDynamicRange);
  }
  int magnitudePredictorModeTS(int mode, int scanPos, const TCoeff *coeff,
                               const TsFixedPrediction::R4SignView *signs = nullptr) const
  {
    if (!TsFixedPrediction::componentEnabled(mode, m_compID == COMP_Y)) { return -1; }
    if (mode == 0) { return 0; }
    if (mode == 1) { return -1; } // Native path, also used by macro-OFF builds.
    if (TsFixedPrediction::r16(mode)) { return r16ActionTS(mode, scanPos, coeff).predictor; }
    if (TsFixedPrediction::r15(mode))
    {
      CHECK(tsR15Active(),"R15 requires the full multi-target action, not a single predictor");
      return -1; // Native behaviour on non-target paths, including BDPCM.
    }
    if (TsFixedPrediction::r14(mode))
    {
      // TSRC-disabled, non-TS and BDPCM remain native even when this runtime is
      // selected. Decoder-visible target scope is frozen in the constructor.
      return m_tsR14Active ? prepareTsR14(scanPos,coeff).predictor : -1;
    }
    if (TsFixedPrediction::r13(mode))
    {
      const int scope=TsFixedPrediction::r13DiagnosticScope();
      if((scope==1 && m_compID!=COMP_Y) || (scope==2 && m_compID==COMP_Y)) { return -1; }
      int h[5]; r13SupportTS(scanPos,coeff,h);
      return TsFixedPrediction::r13Predict(TsFixedPrediction::r13PublicMode(mode),h,m_tsRice,m_maxLog2TrDynamicRange);
    }
#if JVET_BJUT_TS_R36_EXACT_OPT
    if(TsFixedPrediction::r3Local(mode) || TsFixedPrediction::r6(mode))
    {
      // Native scan already stores exactly these coordinates; no per-query
      // integer division is needed to reconstruct them from raster position.
      const auto &point=m_scan[scanPos];
      const int pos=point.idx,x=point.x,y=point.y;
      const auto a=[&](int dx,int dy) { return std::abs(int(coeff[pos+dx+dy*int(m_width)])); };
      const int h[5]={x?a(-1,0):0,y?a(0,-1):0,x && y?a(-1,-1):0,x>=2?a(-2,0):0,y>=2?a(0,-2):0};
      return TsFixedPrediction::r36Predict(mode,h,m_tsRice,m_maxLog2TrDynamicRange);
    }
#endif
    if (TsFixedPrediction::r12(mode))
    {
      if (m_bdpcm != BdpcmMode::NONE) { return -1; }
      return r12ActionTS(TsFixedPrediction::r12PublicMode(mode),scanPos,coeff).predictor;
    }
    if (TsFixedPrediction::r11(mode))
    {
      if (m_bdpcm != BdpcmMode::NONE) { return -1; }
      return r11PredictionTS(TsFixedPrediction::r11PublicMode(mode),scanPos,coeff).action().predictor;
    }
    if (TsFixedPrediction::r10(mode))
    {
      if (m_bdpcm != BdpcmMode::NONE) { return -1; }
      return r10PredictionTS(TsFixedPrediction::r10PublicMode(mode),scanPos,coeff).action().predictor;
    }
    if (TsFixedPrediction::r9(mode))
    {
      if (m_bdpcm != BdpcmMode::NONE) { return -1; }
      return r9PredictionTS(TsFixedPrediction::r9PublicMode(mode),scanPos,coeff).action.predictor;
    }
    if (TsFixedPrediction::r8(mode))
    {
      if (m_bdpcm != BdpcmMode::NONE) { return -1; }
      return r8PredictorOnlyTS(TsFixedPrediction::r8PublicMode(mode), scanPos, coeff);
    }
    if (TsFixedPrediction::rateMode(mode))
    {
      if (m_bdpcm != BdpcmMode::NONE) { return -1; }
      const auto d = ratePredictionTS(scanPos, coeff);
      return mode == 32 ? d.winner : d.predictor;
    }
    if (TsFixedPrediction::r6(mode)) { return r6PredictionTS(mode, scanPos, coeff).predictor; }
    if (TsFixedPrediction::r5(mode)) { return r5PredictionTS(mode, scanPos, coeff).predictor; }
    if (TsFixedPrediction::r4(mode)) { return r4PredictionTS(mode, scanPos, coeff, signs).predictor; }
    const int pos = blockPos(scanPos), x = pos % m_width, y = pos / m_width;
    const auto a = [&](int dx, int dy) { return std::abs(int(coeff[pos + dx + dy * m_width])); };
    const int l = x ? a(-1, 0) : 0, u = y ? a(0, -1) : 0;
    const int d = x && y ? a(-1, -1) : 0;
    const int ll = x >= 2 ? a(-2, 0) : 0, uu = y >= 2 ? a(0, -2) : 0;
    if (mode == 9 || mode == 10 || TsFixedPrediction::r3Local(mode))
    {
      // These five offsets precede the current position in the native grouped
      // diagonal scan, including rectangular TU/CG boundaries (unit tested).
      const int available[] = {l, u, d, ll, uu};
      int nonzero[5], n = 0;
      for (int value : available) { if (value) { nonzero[n++] = value; } }
      return TsFixedPrediction::r3Local(mode) ?
        TsFixedPrediction::guardedLocalPredict(std::max(l, u), nonzero, n, m_tsRice, m_maxLog2TrDynamicRange).predictor :
        TsFixedPrediction::localPredict(mode, std::max(l, u), nonzero, n, m_tsRice, m_maxLog2TrDynamicRange);
    }
    return TsFixedPrediction::predict(mode, x, y, l, u, d, ll, uu);
  }
  // Replay actual syntax budget on final q; R2-F additionally owns virtual contexts.
  // RDOQ's approximate budget differs from the writer's three-pass traversal;
  // a private replay budget is essential for identical historical scores.
  void finishTsPredictorCG(const TCoeff *coeff, bool trace = false, bool verifyBudget = false, bool report = false);
  void finishTsR4CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report);
  void finishTsR5CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report);
  void finishTsR6CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report);
  void finishTsR8CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report);
  void finishTsR9CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report);
  void finishTsR10CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report);
  void finishTsR11CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report);
  void finishTsR12CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report);
  void finishTsR13CG(const TCoeff *coeff, bool trace, bool verifyBudget, bool report);
  void observeTsR13Diagnostic(const TCoeff *coeff,const Ctx &entryContext);
  void finishTsR14CG(const TCoeff *coeff, bool trace, bool report);
  int64_t tsPredictorState() const { return m_tsState; } // Read-only validation/trace access.
  int64_t tsPredictorRecentMargin() const { return m_tsRecentMargin; }
  int tsPathWeight10() const { return m_tsPath10; }
  int tsPathWeight2() const { return m_tsPath2; }
#endif

  int deriveModCoeff(int rightPixel, int belowPixel, TCoeff absCoeff, const bool bdpcm, int prediction = -1, int protect = 0)
  {

    if (absCoeff == 0)
    {
      return 0;
    }
    int pred1, absBelow = abs(belowPixel), absRight = abs(rightPixel);

    int absCoeffMod = int(absCoeff);

    if (!bdpcm)
    {
      pred1 = prediction < 0 ? std::max(absBelow, absRight) : prediction;
      if (protect) { return TsFixedPrediction::remap(int(absCoeff),{pred1,protect}); }

      if (absCoeffMod == pred1)
      {
        absCoeffMod = 1;
      }
      else
      {
        absCoeffMod = absCoeffMod < pred1 ? absCoeffMod + 1 : absCoeffMod;
      }
    }

    return (absCoeffMod);
  }

  TCoeff decDeriveModCoeff(int rightPixel, int belowPixel, TCoeff absCoeff, int prediction = -1, int protect = 0)
  {

    if (absCoeff == 0)
    {
      return 0;
    }

    int pred1, absBelow = abs(belowPixel), absRight = abs(rightPixel);
    pred1 = prediction < 0 ? std::max(absBelow, absRight) : prediction;
    if (protect) { return TsFixedPrediction::inverseRemap(int(absCoeff),{pred1,protect}); }

    TCoeff absCoeffMod;

    if (absCoeff == 1 && pred1 > 0)
    {
      absCoeffMod = pred1;
    }
    else
    {
      absCoeffMod = absCoeff - (absCoeff <= pred1);
    }
    return (absCoeffMod);
  }

  unsigned templateAbsSumTS(int scanPos, const TCoeff *coeff) { return 1; }

  int remRegBins;

  unsigned getBaseLevel() { return m_cctxBaseLevel; };
  void     setBaseLevel(int value) { m_cctxBaseLevel = value; };
  TCoeff   getHistValue() { return m_histValue; };
  void     setHistValue(TCoeff value) { m_histValue = value; };
  bool     getUpdateHist() { return m_updateHist; };
  void     setUpdateHist(bool value) { m_updateHist = value; };

private:
#if JVET_BJUT_TS_FIXED_PREDICTOR
  int m_tsQp = 0;
  int64_t m_tsState = 0;
  int64_t m_tsRecentMargin = 0; // R3 certificate of exactly the immediately preceding final CG.
  int m_tsHistoryBins = 0;
  int m_tsR11HistoryBins = 0; // Observation replay only; never shared with older state machines.
  int m_tsR12HistoryBins = 0; // Separate final-Writer observation/trace budget.
  int m_tsR13EntryBins = -1; // Same-CG observation snapshot only; never used to select p.
  TsFixedPrediction::R14Config m_tsR14Config{};
  bool m_tsR16Active = false;
  bool m_tsR16UseReject = false;
  bool m_tsR14Active=false;
  int m_tsR15Mode=0;
  int m_tsR14State=0,m_tsR14EntryState=0;
  int m_tsR14Pass1=-1,m_tsR14Pass2=-1;
  // Optional FINAL-Writer observations, never read by the predictor. A zero CG
  // preserves the pending next-event pair; all of these reset with this TU.
  int m_tsR14ObsEligible=0,m_tsR14ObsFirstWeight=-1;
  bool m_tsR14ObsPChanged=false,m_tsR14ObsPair=false;
  bool m_tsR14ObsPhase=false;
  int m_tsR14ObsBefore=0,m_tsR14ObsAfter=0,m_tsR14ObsCG=-1,m_tsR14ObsDirection=0;
  int m_tsRice = 1;
  int m_tsPoc = 0;
  int m_tsTuX = 0,m_tsTuY = 0; // Diagnostic coordinates only; never used by decisions.
  bool m_tsIntra = false;
  bool m_tsVirtualReady = false;
  int m_tsVirtualBins = 0;
  Ctx m_tsVirtualCtx; // Default Ctx allocates no probability store; lazy for R2-F only.
  TsFixedPrediction::RateSnapshot m_tsRateSnapshot;
  int m_tsPath10 = 1, m_tsPath2 = 1; // C02: private TU-local, constant throughout a CG.
  std::vector<int> m_tsScanIndex; // R9/R10 immutable inverse native scan.
  mutable std::vector<TsFixedPrediction::R10CacheEntry> m_tsExpertCache;
#endif
  // constant
  const CompID             m_compID;
  const ChannelType        m_chType;
  const int                m_nstIdx;
  const unsigned           m_width;
  const unsigned           m_height;
  const unsigned           m_log2CGWidth;
  const unsigned           m_log2CGHeight;
  const unsigned           m_log2CGSize;
  const unsigned           m_widthInGroups;
  const unsigned           m_heightInGroups;
  const unsigned           m_log2BlockWidth;
  const unsigned           m_log2BlockHeight;
  const unsigned           m_maxNumCoeff;
  const bool               m_signHiding;
  const bool               m_extendedPrecision;
  const int                m_maxLog2TrDynamicRange;
  const ScanElement       *m_scan;
  const ScanElement       *m_scanCG;
  const bool               m_switchCondition;
  const CtxSet             m_CtxSetLastX;
  const CtxSet             m_CtxSetLastY;
  const unsigned           m_maxLastPosX;
  const unsigned           m_maxLastPosY;
  const int                m_lastOffsetX;
  const int                m_lastOffsetY;
  const int                m_lastShiftX;
  const int                m_lastShiftY;
  const TCoeff             m_minCoeff;
  const TCoeff             m_maxCoeff;
  // modified
  int                      m_scanPosLast;
  int                      m_subSetId;
  int                      m_subSetPos;
  int                      m_subSetPosX;
  int                      m_subSetPosY;
  int                      m_minSubPos;
  int                      m_maxSubPos;
  unsigned                 m_sigGroupCtxId;
  TCoeff                   m_tmplCpSum1;
  int                      m_tmplCpDiag;
  unsigned                 m_sigGroupCtxIdSwitch;
  unsigned                 m_sigGroupCtxIdTSSwitch;
  CtxSet                   m_sigFlagCtxSet[4];
  CtxSet                   m_gtxFlagCtxSet[4];
  unsigned                 m_sigGroupCtxIdTS;
  CtxSet                   m_tsSigFlagCtxSet;
  CtxSet                   m_tsParFlagCtxSet;
  CtxSet                   m_tsGtxFlagCtxSet;
  CtxSet                   m_tsLrg1FlagCtxSet;
  CtxSet                   m_tsSignFlagCtxSet;
  std::bitset<MLS_GRP_NUM> m_sigCoeffGroupFlag;
  const BdpcmMode          m_bdpcm;
  Size                     m_signPredArea;
  uint32_t                 m_numSignsPredArea;
  int                      m_cctxBaseLevel;
  TCoeff                   m_histValue;
  bool                     m_updateHist;
};

class CUCtxIntra
{
public:
  CUCtxIntra() : mpmListSize(0) {}
  ~CUCtxIntra() {}
  uint8_t mpmList[NUM_MOST_PROBABLE_MODES];
  uint8_t nonMPMList[NUM_NON_MPM_MODES];
  int     mpmListSize;
};

class CUCtx : public CUCtxIntra
{
public:
  CUCtx() : isDQPCoded(false), isChromaQpAdjCoded(false), qgStart(false)
  {
    violatesLfnstConstrained.fill(false);
    lfnstLastScanPos           = false;
    violatesMtsCoeffConstraint = false;
    mtsLastScanPos             = false;
    mtsCoeffAbsSum             = 0;
    mpmListSize                = 0;
  }
  CUCtx(int _qp) : CUCtxIntra(), isDQPCoded(false), isChromaQpAdjCoded(false), qgStart(false), qp(_qp)
  {
    violatesLfnstConstrained.fill(false);
    lfnstLastScanPos           = false;
    violatesMtsCoeffConstraint = false;
    mtsLastScanPos             = false;
    mtsCoeffAbsSum             = 0;
    mpmListSize                = 0;
  }
  ~CUCtx() {}

public:
  bool                         isDQPCoded;
  bool                         isChromaQpAdjCoded;
  bool                         qgStart;
  bool                         lfnstLastScanPos;
  int8_t                       qp;   // used as a previous(last) QP and for QP prediction
  EnumArray<bool, ChannelType> violatesLfnstConstrained;
  bool                         violatesMtsCoeffConstraint;
  bool                         mtsLastScanPos;
  int64_t                      mtsCoeffAbsSum;
};

struct DeriveCtx
{
  const CodingUnit *cuRestrictedLeft[to_underlying(ChannelType::NUM)]  = { nullptr, nullptr };
  const CodingUnit *cuRestrictedAbove[to_underlying(ChannelType::NUM)] = { nullptr, nullptr };

  void setNeighbourCus(const CodingStructure &cs, const UnitArea &ua, const ChannelType ch);
  void CtxSplit(const CodingStructure &cs, Partitioner &partitioner, unsigned &ctxSpl, unsigned &ctxQt, unsigned &ctxHv,
                unsigned &ctxHorBt, unsigned &ctxVerBt, bool *canSplit = nullptr) const;
  static unsigned CtxQtCbf(const CompID compID, const bool prevCbf = false);
  unsigned        CtxInterDir(const CodingUnit &cu) const;
  unsigned        CtxSkipFlag(const CodingUnit &cu) const;
  unsigned        CtxAffineFlag(const CodingUnit &cu) const;
  unsigned        CtxBMMrgFlag(const CodingUnit &cu) const;
  unsigned        CtxPredModeFlag(const CodingUnit &cu) const;
  unsigned        CtxIBCFlag(const CodingUnit &cu) const;
  unsigned        CtxMipFlag(const CodingUnit &cu) const;
  unsigned        CtxDimdFlag(const CodingUnit &cu) const;
  unsigned        CtxTimdFlag(const CodingUnit &cu) const;
  unsigned        CtxSgpmFlag(const CodingUnit &cu) const;
  static unsigned CtxPltCopyFlag(const unsigned prevRunType, const unsigned dist);
};

#endif   // __CONTEXTMODELLING__
