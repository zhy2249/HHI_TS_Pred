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

void CoeffCodingContext::initSubblock(int SubsetId, bool sigGroupFlag)
{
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

#if JVET_BJUT_ATG_E10
#include "Picture.h"
#include "UnitTools.h"
#if JVET_BJUT_ATG_E10 == 2
namespace e10 {
inline void splitView(State &p, const CodingStructure &cs, Partitioner &partitioner, const bool (&canSpl)[6],
                      const CodingUnit *left, const CodingUnit *above)
{
  auto &a = p.a;
  a = {};
  p.qpReady=true;
  a.phase = 1;
  a.inter = !cs.slice->isIntra();
  a.qp = cs.slice->m_iSliceQp + 64;
  const auto ch = partitioner.chType;
  const auto &blk = partitioner.currArea().block(ch);
  a.channel = to_underlying(ch);
  a.lw = e10::bits(blk.width);
  a.lh = e10::bits(blk.height);
  a.depth = partitioner.currDepth;
  a.qt = partitioner.currQtDepth;
  a.bt = partitioner.currBtDepth;
  a.split = unsigned(partitioner.currPartLevel().split);
  a.part = partitioner.currPartIdx();
  for (unsigned j = 0; j < 6; ++j) a.legal |= unsigned(canSpl[j]) << j;
  const auto nearby = [&](const CodingUnit *u, uint16_t &w, uint16_t &h) {
    if (!u) return;
    w = e10::bits(u->block(ch).width);
    h = e10::bits(u->block(ch).height);
  };
  nearby(left, a.lw0, a.lh0);
  nearby(above, a.aw0, a.ah0);
}
unsigned typeOf(const CodingUnit &cu)
{
  if (CU::isIntra(cu))
    return cu.mipFlag ? 2 : cu.dimdFlag ? 3 : cu.timdFlag ? 4 : cu.sgpm ? 5 : 1;
  if (CU::isIBC(cu)) return 6;
  return cu.skip ? 7 : cu.affine ? 8 : cu.mergeFlag ? 9 : 10;
}
inline unsigned residual(const CodingUnit &cu)
{
  if (cu.skip || CU::isPLT(cu) || !cu.firstTU) return 0;
  const auto &tu=*cu.firstTU;
  unsigned y = tu.blocks[COMP_Y].valid() && TU::getCbf(tu,COMP_Y);
  unsigned b = tu.blocks[COMP_Cb].valid() && TU::getCbf(tu,COMP_Cb);
  unsigned r = tu.blocks[COMP_Cr].valid() && TU::getCbf(tu,COMP_Cr);
  return y+2*b+4*r;
}
// A TU with no signalled last position contributes no frequency evidence.
inline unsigned spanOf(const CodingUnit &cu,unsigned &fill)
{
  fill=0;
  if (cu.skip || CU::isPLT(cu) || !cu.firstTU) return 0;
  const auto &tu=*cu.firstTU;
  const auto id=tu.blocks[COMP_Y].valid() ? COMP_Y : COMP_Cb;
  if (!tu.blocks[id].valid() || !TU::getCbf(tu,id) || tu.mtsIdx[id]==MtsType::SKIP) return 0;
  const unsigned area=tu.blocks[id].area();
  const int last=tu.lastPos[id];
  if (unsigned(last)>=area) return 0;
  const unsigned scale=bits(unsigned(last)+1);
  fill=1+std::min(16u,16*scale/bits(area));
  return scale;
}
inline void contact(Evidence &e,unsigned edge,const CodingUnit *u,const CodingStructure &cs,const Partitioner &part)
{
  if (!u) return;
  const auto ch=part.chType;
  const auto &rect=part.currArea().block(ch);
  const auto ref=part.currArea().lumaPos();
  const unsigned slice=cs.slice->m_independentSliceIdx,tile=cs.pps->getTileIdx(ref);
  const int len=edge?rect.width:rect.height;
  const int thick=edge?rect.height:rect.width;
  const Position origin=rect.pos();
  int off=0;
  unsigned act=0,skip=0,narrow=0, weight=0, intensity=0, strong=0;
  while(u && off<len)
  {
    const auto &k=u->block(ch);
    const int span=edge?k.width:k.height;
    const int perp=edge?k.height:k.width;
    const int from=edge?k.x-rect.x:k.y-rect.y;
    const int until=std::min(len,from+span);
    if (until<=off) break;
    const int size=until-off;
    ++e.pieces[edge];
    if (!off)
    {
      e.offset[edge]=1+unsigned(from<0)+2*unsigned(from+span>len);
      e.cover[edge]=1+8*size/len;
    }
    if (until*2==len)e.half[edge]=1;
    if (until*4==len || until*4==3*len)e.flags[edge]|=1;
    unsigned fill;
    const unsigned band=spanOf(*u,fill);
    if(!off)
    {
      (edge?e.bandA:e.bandL)=band;
      (edge?e.fillA:e.fillL)=fill;
    }
    weight+=size*fill;
    intensity+=size*band;
    if (band>=4) strong+=size;
    if (band>e.highest[edge]) e.highest[edge]=band;
    if (perp<thick)narrow+=size;
    if (u->skip)skip+=size;
    if (residual(*u))act+=size;
    off=until;
    if (off==len)break;
    const Position p=edge?origin.offset(off,-1):origin.offset(-1,off);
    u=cs.getCURestricted(p,origin,slice,tile,ch);
  }
  e.peaks[edge]=intensity/len; e.mean[edge]=weight/len; e.strong[edge]=8*strong/len;
  e.thin[edge]=1+8*skip/len;
  e.support[edge]=1+8*act/len;
  e.narrow[edge]=1+8*narrow/len;
}
inline void readNeighbours(Evidence &e,const CodingUnit *l,const CodingUnit *u,const CodingStructure &cs,const Partitioner &part)
{
  e={};
  if(l) {e.left=1+residual(*l);}
  if(u) {e.above=1+residual(*u);}
  const auto &x=part.currArea().block(part.chType);
  e.xclass=unsigned(x.x/x.width)&3;
  e.yclass=unsigned(x.y/x.height)&3;
  contact(e,0,l,cs,part);contact(e,1,u,cs,part);
  e.dep=cs.slice->m_depQuantEnabledIdc;
  e.type=unsigned(cs.slice->m_uiTLayer)+1;
}

void enterNode(State& s,const CodingStructure&cs,Partitioner&part,
                      const bool (&canSpl)[6],const CodingUnit*left,const CodingUnit*above){
  splitView(s,cs,part,canSpl,left,above);
  readNeighbours(s.evidence,left,above,cs,part);
}
} // namespace e10

#else
namespace e10 {
#if JVET_BJUT_ATG_E10 == 3
inline void splitView(State &p, const CodingStructure &cs, Partitioner &partitioner, const bool (&canSpl)[6],
                      const CodingUnit *left, const CodingUnit *above)
{
  auto &a = p.a;
  a = {};
  p.seenNode = true;
  a.phase = 1;
  a.inter = !cs.slice->isIntra();
  a.qp = cs.slice->m_iSliceQp + 64;
  const auto ch = partitioner.chType;
  const auto &blk = partitioner.currArea().block(ch);
  a.channel = to_underlying(ch);
  a.lw = e10::bits(blk.width);
  a.lh = e10::bits(blk.height);
  a.depth = partitioner.currDepth;
  a.qt = partitioner.currQtDepth;
  a.bt = partitioner.currBtDepth;
  a.split = unsigned(partitioner.currPartLevel().split);
  a.part = partitioner.currPartIdx();
  for (unsigned j = 0; j < 6; ++j) a.legal |= unsigned(canSpl[j]) << j;
  const auto nearby = [&](const CodingUnit *u, uint16_t &w, uint16_t &h, uint16_t &m) {
    if (!u) return;
    w = e10::bits(u->block(ch).width);
    h = e10::bits(u->block(ch).height);
    // Mirror cu_skip_flag and cu_residual. The encoder's RDO rootCbf is private
    // for intra/PLT. The reader keeps its initial true value except when
    // cu_skip_flag clears it for a luma CU in an I slice with IBC enabled.
    const bool implicit = CU::isIntra(*u) || CU::isPLT(*u);
    const bool initial = !(u->Y().valid() && u->slice->isIntra() && u->slice->m_ibcFlag);
    const bool root = !u->skip && (implicit ? initial : (u->mergeFlag || u->rootCbf));
    m = 1 + unsigned(u->skip) + 2 * unsigned(CU::isIntra(*u)) + 4 * unsigned(root);
  };
  nearby(left, a.lw0, a.lh0, a.left);
  nearby(above, a.aw0, a.ah0, a.above);
}
unsigned typeOf(const CodingUnit &cu)
{
  if (CU::isIntra(cu))
    return cu.mipFlag ? 2 : cu.dimdFlag ? 3 : cu.timdFlag ? 4 : cu.sgpm ? 5 : 1;
  if (CU::isIBC(cu)) return 6;
  return cu.skip ? 7 : cu.affine ? 8 : cu.mergeFlag ? 9 : 10;
}
#endif
inline unsigned residual(const CodingUnit &cu)
{
  if (cu.skip || CU::isPLT(cu) || !cu.firstTU) return 0;
  const auto &tu=*cu.firstTU;
  unsigned y = tu.blocks[COMP_Y].valid() && TU::getCbf(tu,COMP_Y);
  unsigned b = tu.blocks[COMP_Cb].valid() && TU::getCbf(tu,COMP_Cb);
  unsigned r = tu.blocks[COMP_Cr].valid() && TU::getCbf(tu,COMP_Cr);
  return y+2*b+4*r;
}
// A TU with no signalled last position contributes no frequency evidence.
inline unsigned spanOf(const CodingUnit &cu,unsigned &fill)
{
  fill=0;
  if (cu.skip || CU::isPLT(cu) || !cu.firstTU) return 0;
  const auto &tu=*cu.firstTU;
  const auto id=tu.blocks[COMP_Y].valid() ? COMP_Y : COMP_Cb;
  if (!tu.blocks[id].valid() || !TU::getCbf(tu,id) || tu.mtsIdx[id]==MtsType::SKIP) return 0;
  const unsigned area=tu.blocks[id].area();
  const int last=tu.lastPos[id];
  if (unsigned(last)>=area) return 0;
  const unsigned scale=bits(unsigned(last)+1);
  fill=1+std::min(16u,16*scale/bits(area));
  return scale;
}
#if JVET_BJUT_ATG_E10 == 3
inline void contact(Evidence &e,unsigned edge,const CodingUnit *u,const CodingStructure &cs,const Partitioner &part)
{
  if (!u) return;
  const auto ch=part.chType;
  const auto &rect=part.currArea().block(ch);
  const auto ref=part.currArea().lumaPos();
  const unsigned slice=cs.slice->m_independentSliceIdx,tile=cs.pps->getTileIdx(ref);
  const int len=edge?rect.width:rect.height;
  const int thick=edge?rect.height:rect.width;
  const Position origin=rect.pos();
  int off=0;
  unsigned act=0,skip=0,narrow=0, weight=0, intensity=0, strong=0;
  while(u && off<len)
  {
    const auto &k=u->block(ch);
    const int span=edge?k.width:k.height;
    const int perp=edge?k.height:k.width;
    const int from=edge?k.x-rect.x:k.y-rect.y;
    const int until=std::min(len,from+span);
    if (until<=off) break;
    const int size=until-off;
    ++e.pieces[edge];
    if (!off)
    {
      e.offset[edge]=1+unsigned(from<0)+2*unsigned(from+span>len);
      e.cover[edge]=1+8*size/len;
    }
    if (until*2==len)e.half[edge]=1;
    if (until*4==len || until*4==3*len)e.flags[edge]|=1;
    unsigned fill;
    const unsigned band=spanOf(*u,fill);
    if(!off)
    {
      (edge?e.bandA:e.bandL)=band;
      (edge?e.fillA:e.fillL)=fill;
    }
    weight+=size*fill;
    intensity+=size*band;
    if (band>=4) strong+=size;
    if (band>e.highest[edge]) e.highest[edge]=band;
    if (perp<thick)narrow+=size;
    if (u->skip)skip+=size;
    if (residual(*u))act+=size;
    off=until;
    if (off==len)break;
    const Position p=edge?origin.offset(off,-1):origin.offset(-1,off);
    u=cs.getCURestricted(p,origin,slice,tile,ch);
  }
  e.peaks[edge]=intensity/len; e.mean[edge]=weight/len; e.strong[edge]=8*strong/len;
  e.thin[edge]=1+8*skip/len;
  e.support[edge]=1+8*act/len;
  e.narrow[edge]=1+8*narrow/len;
}
inline void readNeighbours(Evidence &e,const CodingUnit *l,const CodingUnit *u,const CodingStructure &cs,const Partitioner &part)
{
  e={};
  if(l) {e.left=1+residual(*l);e.lm=typeOf(*l);}
  if(u) {e.above=1+residual(*u);e.am=typeOf(*u);}
  const auto &x=part.currArea().block(part.chType);
  e.xclass=unsigned(x.x/x.width)&3;
  e.yclass=unsigned(x.y/x.height)&3;
  contact(e,0,l,cs,part);contact(e,1,u,cs,part);
  e.dep=cs.slice->m_depQuantEnabledIdc;
  e.type=unsigned(cs.slice->m_uiTLayer)+1;
}
#endif
// One byte per 4x4 luma support. Store only after the entire CU has been parsed.
inline uint8_t leafLabel(const CodingUnit&cu)
{
  unsigned area=std::min(15u,e10::bits(cu.Y().width)+e10::bits(cu.Y().height)-1u);
  if(cu.skip)return uint8_t(16*area);
  if(CU::isPLT(cu)||!cu.firstTU)return uint8_t(16*area+1u);
  unsigned fill;
  const unsigned b=e10::spanOf(cu,fill);
  const unsigned intra=CU::isIntra(cu)||CU::isIBC(cu);
  const unsigned code=b ? 4u+intra*6u+std::min(5u,(b-1)>>1)
                        : intra?3u:e10::residual(cu)?2u:1u;
  return uint8_t(16*area+code);
}
inline void queryLabels(const Map6&map,const CompArea&q,uint16_t *t)
{
  unsigned minA=16,maxA=0,sumA=0,small=0,large=0,ia=0,skip=0,active=0,full=0;
  unsigned cnt=0,peak=0,total=0,ax[4]{},bx[4]{};
  const unsigned now=e10::bits(q.width)+e10::bits(q.height)-1;
  for(unsigned k=0;k<5;k++){
    int cx=q.x+((q.width*(k==4?2:2*(k&1)+1))>>2);
    int cy=q.y+((q.height*(k==4?2:(k&2)+1))>>2);
    unsigned key=map.get(cx,cy),area=key>>4,cls=key&15;
    if (!area)continue;
    unsigned freq=cls<4?0:1+((cls-4)%6);
    minA=std::min(minA,area);maxA=std::max(maxA,area);
    sumA+=area;small+=area<now;large+=area>now;++cnt;
    ia+=cls==3||cls>=10;skip+=cls==0;active+=cls>=4;full+=freq>=3;
    peak=std::max(peak,freq);total+=freq;
    if(k<4){ax[k]=area;bx[k]=freq;}
    else{
       t[74]=area;t[75]=32+now-area;
       t[89]=cls;t[90]=freq;t[91]=32+2*freq-area;t[92]=area+2*freq;
    }
  }
  if(!cnt)return;
  auto gap=[](unsigned x,unsigned y){return unsigned(std::abs(int(x)-int(y)));};
  t[76]=minA;t[77]=maxA;t[78]=maxA-minA;t[79]=sumA;
  t[80]=32+now-minA;t[81]=32+now-maxA;t[82]=96+now*cnt-sumA;
  t[83]=small;t[84]=large;
  t[85]=gap(ax[0]+ax[1],ax[2]+ax[3]);t[86]=gap(ax[0]+ax[2],ax[1]+ax[3]);
  t[87]=t[85]>t[86];t[88]=cnt;
  t[93]=ia;t[94]=skip;t[95]=active;t[96]=full;
  t[97]=peak;t[98]=total;t[99]=96+total*2-sumA;
  t[100]=gap(bx[0]+bx[1],bx[2]+bx[3]);t[101]=gap(bx[0]+bx[2],bx[1]+bx[3]);
  t[102]=t[100]>t[101];t[103]=32+peak-t[90];
  t[104]=32+t[90]*cnt-total;t[105]=peak+now;
}
void capture(const CodingUnit &cu)
{
  if(!cu.Y().valid()||!isLuma(cu.chType))return;
  auto *pic=cu.cs->picture;
  auto &m=pic->e10Labels;
  if(m.poc!=pic->m_poc)m.init(*pic);
  m.store(cu.Y(),leafLabel(cu));
}
// Both pixels and CU labels must describe the same primary picture. List
// numbers are not time directions. Work with signed POCs in the active RPLs.
static TemporalPair selectReferences(const Slice &sl)
{
  TemporalPair pair;
  pair.ready = true;
  if (sl.isIntra()) return pair;
  if (sl.isIRAP()) return pair;

  const Picture *nearest[2]{}, *next[2]{};
  const auto distance = [&](const Picture *p) { return std::abs(int64_t(p->m_poc) - sl.m_poc); };
  for (const auto list : { RPL0, RPL1 })
  {
    if (list == RPL1 && !sl.isInterB()) continue;
    for (int i = 0; i < sl.m_numRefIdx[list]; ++i)
    {
      const auto *p = sl.getRefPic(list, i);
      // The decoder also marks generated unavailable pictures reconstructed.
      // Those placeholders have no decoded picture header or valid motion map.
      if (!p || p == sl.m_pic || sl.m_isUsedAsLongTerm[list][i] || p->m_layerId != int(sl.m_nuhLayerId) ||
          p->m_temporalId > sl.m_uiTLayer || !p->m_referenced || !p->m_reconstructed ||
          p->m_unscaledPic != p || !p->m_cs || !p->m_cs->slice || p->m_slices.empty() ||
          !p->m_slices.front() || !p->m_slices.front()->m_picHeader || p->isRefScaled(sl.m_pps) ||
          p->m_poc != sl.getRefPOC(list, i) || p->m_poc == sl.m_poc)
      {
        continue;
      }
      // Leading RASLs may use pre-CRA references on continuous decode.
      // Trailing pictures must give the same result after a CRA seek.
      if (sl.m_iAssociatedIRAPType == NAL_UNIT_CODED_SLICE_CRA &&
          sl.m_eNalUnitType != NAL_UNIT_CODED_SLICE_RASL && p->m_poc < sl.m_iAssociatedIRAPPOC)
      {
        continue;
      }
      const int side = p->m_poc > sl.m_poc;
      const Picture *&first = nearest[side];
      if (!first || distance(p) < distance(first))
      {
        next[side] = first;
        first = p;
      }
      else if (!next[side] && p->m_poc != first->m_poc)
      {
        next[side] = p;
      }
    }
  }
  // When opposite references are missing, retain a companion in
  // list order. A new nearest reference displaces the previous one.
  // Prefer a bracket. For an equidistant pair, use the closer temporal
  // layer for texture, motion and labels, then prefer the earlier POC.
  const auto *past = nearest[0];
  const auto *future = nearest[1];
  const int side = future && (!past || distance(future) < distance(past) ||
                              (distance(future) == distance(past) && future->m_temporalId > past->m_temporalId));
  pair.primary = nearest[side];
  pair.secondary = nearest[1 - side] ? nearest[1 - side] : next[side];
  // Compute reference geometry once per slice or entropy reset. The same
  // rules apply to all lists. No decision uses the SPS reorder limit.
  if (pair.primary)
  {
    const Picture &p = *pair.primary;
    pair.distance = uint8_t(bits(unsigned(distance(&p))));
    pair.qualityGap = uint8_t(std::clamp(64 + sl.m_iSliceQp - p.m_slices.front()->m_iSliceQp, 0, 159));
    pair.intra = p.m_slices.front()->isIntra() ? 2 : 1;
    if (pair.secondary)
    {
      pair.arrangement = (p.m_poc < sl.m_poc) != (pair.secondary->m_poc < sl.m_poc) ? 2 : 1;
      pair.span = uint8_t(bits(unsigned(std::abs(int64_t(pair.secondary->m_poc) - p.m_poc))));
    }
  }
  return pair;
}

// A collocated MV is indexed in its owning slice, not the current slice
// or the last slice of the picture. Read saved POCs, never an older DPB pointer.
static int motionBaseline(const Picture &src, const Picture *dst, const MotionInfo &mi, RefPicList &chosen)
{
  const Slice *owner = nullptr;
  for (const auto *slice : src.m_slices)
  {
    if (slice && slice->m_independentSliceIdx == mi.sliceIdx)
    {
      owner = slice;
      break;
    }
  }
  if (!owner) return 0;
  const int64_t span = dst ? int64_t(src.m_poc) - dst->m_poc : 0;
  int best = 0;
  for (const auto list : { RPL0, RPL1 })
  {
    const int i = mi.refIdx[list];
    if (!(mi.interDir & (1 << list)) || i < 0 || i >= owner->m_numRefIdx[list] ||
        owner->m_isUsedAsLongTerm[list][i]) continue;
    const int64_t base = int64_t(src.m_poc) - owner->getRefPOC(list, i);
    if (!base || std::abs(base) > 2048) continue;
    // A direct link wins. Otherwise prefer the matching direction, then
    // the endpoint nearest the second picture. L0 breaks exact ties.
    const bool same = base * span >= 0;
    const bool prior = best * span >= 0;
    if (!best || (same != prior ? same : std::abs(base - span) < std::abs(best - span)))
    {
      chosen = list;
      best = int(base);
      if (base == span) break;  // An exact endpoint cannot be improved.
    }
  }
  return best;
}

inline void query6(const Picture *p,const Partitioner&part,uint16_t *t)
{
  if(!p||!isLuma(part.chType))return;
  const auto &tmap=p->e10Labels;
  if(tmap.poc==p->m_poc && !tmap.cells.empty())
     queryLabels(tmap,part.currArea().Y(),t);
}

inline void sampleBase(const CodingStructure &cs,const Partitioner &part,const TemporalPair &refs,
                       uint16_t *t,bool rich,bool relative,bool transport)
{
  std::fill_n(t,rich?74:25,uint16_t(0));
  auto &sl=*cs.slice;
  const auto *p=refs.primary;
  if(!p)return;
  const auto v=p->getRecoBuf(COMP_Y);
  const auto &rect=part.currArea().Y();
  int x=rect.x,y=rect.y,w=rect.width,h=rect.height;
  if(x<0||y<0||x+w>int(v.width)||y+h>int(v.height))return;
  const auto *other=refs.secondary;
  auto b1=other?other->getRecoBuf(COMP_Y):CPelBuf(v);
  if (v.width!=b1.width||v.height!=b1.height)return;
  unsigned sum=0,lo=65535,hi=0,dx=0,dy=0,dmax=0,peak=0,delta=0,curv=0;
  unsigned grad[4]{},step[4]{};
  for(int j=0;j<4;j++)for(int i=0;i<4;i++){
    const int xx=x+((w*(2*i+1))>>3),yy=y+((h*(2*j+1))>>3);
    const auto *q=v.buf+yy*v.stride+xx;
    unsigned value=unsigned(q[0]);
    sum+=value;lo=std::min(lo,value);hi=std::max(hi,value);
    unsigned d=unsigned(std::abs(int(value)-b1.buf[yy*b1.stride+xx]));
    unsigned sx=std::abs(int(q[0])-q[xx?-1:1]),sy=std::abs(int(q[0])-q[yy?-v.stride:v.stride]);
    dx+=sx;dy+=sy;delta+=d;dmax=std::max(dmax,d);peak=std::max(peak,sx+sy);
    unsigned group=(i>>1)+2*(j>>1);grad[group]+=sx+sy;step[group]+=d;
    if(i&&j)curv+=std::abs(int(q[0])-q[-1]-q[-v.stride]+q[-1-v.stride]);
  }
  t[0]=sum/16;t[1]=hi-lo;t[2]=dx;t[3]=dy;t[4]=dmax;t[5]=peak;t[6]=delta;t[7]=curv;
  t[8]=dx+dy;t[9]=std::max(dx,dy);t[10]=std::min(dx,dy);
  t[11]=64*dx/(dx+dy+1);t[12]=refs.distance;
  t[27]=refs.arrangement;t[28]=refs.qualityGap;t[29]=refs.span;
  t[31]=refs.intra;
  for(int j=0;j<2;j++){
    unsigned *z=j==0?grad:step;
    unsigned high=*std::max_element(z,z+4),low=*std::min_element(z,z+4);
    unsigned i=13+j*6;
    t[i]=high;t[i+1]=low;t[i+2]=high-low;t[i+3]=std::abs(int(z[0]+z[1])-int(z[2]+z[3]));
    t[i+4]=std::abs(int(z[0]+z[2])-int(z[1]+z[3]));t[i+5]=(t[i+4]>t[i+3]);
  }
  if(!rich)return;
  // Locally normalised contrast and activity. All values are available on entry to the node.
  auto log2p=[](unsigned v){return e10::bits(v);};
  const unsigned a0=log2p(w)+log2p(h);
  const unsigned qcode=unsigned(std::clamp(sl.m_iSliceQp+64,0,159));
  const unsigned rng=hi-lo;
  t[32]=6*log2p(rng)+160-qcode;
  t[33]=6*log2p(dx+dy)+160-qcode;
  t[34]=6*log2p(dmax)+160-qcode;
  t[35]=6*log2p(delta)+160-qcode;
  t[36]=a0+log2p(rng);
  t[37]=a0+log2p(dx+dy);
  t[38]=a0+log2p(delta);
  t[39]=32+log2p(rng)-log2p(delta);
  t[40]=32+log2p(rng)-log2p(dx+dy);
  t[41]=32+log2p(dmax)-log2p(rng);
  t[42]=32+log2p(peak)-log2p(dmax);
  t[43]=32+log2p(curv)-log2p(dx+dy);
  if(!p->m_cs || !p->m_cs->slice || !isLuma(part.chType))return;
  static_assert(MV_FRACTIONAL_BITS_INTERNAL==4);
  int dx5[5]{},dy5[5]{};
  unsigned cover=0;
  unsigned minDepth=255,maxDepth=0,depSum=0,nMotion=0,isIBC=0,bi=0,lic=0,bcw=0;
  unsigned maxMotion=0,motionSum=0,refChange=0;
  int xlo=0x7fffffff,ylo=0x7fffffff,xhi=-0x7fffffff,yhi=-0x7fffffff;
  for(int j=0;j<5;j++){
    int px=x+((w*(j==4?2:2*(j&1)+1))>>2);
    int py=y+((h*(j==4?2:(j&2)+1))>>2);
    const Position pos(px,py);
    if(!p->m_cs->area.Y().contains(pos))return;
    if(!relative && sl.m_sps->m_tempPartPredEnabledFlag){
       auto d=p->m_cs->getQtDepthInfo(pos);
       unsigned dep=2*d.qtDepth+d.mttDepth;
       minDepth=std::min(minDepth,dep);maxDepth=std::max(maxDepth,dep);depSum+=dep;
       if(j==4){
          t[44]=d.minQtDepth;t[45]=d.qtDepth;t[46]=d.maxBtDepth;t[47]=d.mttDepth;
          t[48]=dep;t[49]=a0+dep;t[50]=32+int(d.qtDepth)-int(part.currQtDepth);
          t[51]=32+int(d.mttDepth)-int(part.currBtDepth);
       }
    }
    if(!transport)continue;
    const MotionInfo &info=p->m_cs->getMotionInfo(pos);
    if(info.isIBCmot){++isIBC;continue;}
    if(!info.isInter)continue;
    ++nMotion;bi+=info.interDir==3;lic+=info.usesLIC;bcw+=info.bcwIdx!=0;
    auto idx=info.refIdx[RPL0]>=0 ? RPL0:RPL1;
    const int base = motionBaseline(*p, other, info, idx);
    if (!base) continue;
    if(info.refIdx[idx]<0)continue;
    int mvx=info.mv[idx].getHor(),mvy=info.mv[idx].getVer();
    unsigned mag=unsigned(std::abs(mvx)+std::abs(mvy));
    xlo=std::min(xlo,mvx);xhi=std::max(xhi,mvx);
    ylo=std::min(ylo,mvy);yhi=std::max(yhi,mvy);
    maxMotion=std::max(maxMotion,mag);motionSum+=mag;
    refChange+=info.refIdx[idx]>0;
    if(j==4){
       t[52]=log2p(mag)+1;t[53]=log2p(std::abs(mvx));t[54]=log2p(std::abs(mvy));
       t[55]=info.interDir;t[56]=info.refIdx[idx]+1;
    }
    if(!transport || !other)continue;
    const int64_t span=int64_t(p->m_poc)-other->m_poc;
    if(!base||!span||std::abs(base)>2048||std::abs(span)>2048)continue;
    auto scale5=[&](int mv){
      int64_t num=int64_t(mv)*span,den=int64_t(base)*16;
      if(den<0){den=-den;num=-num;}
      int64_t q=(num+(num>=0?den/2:-den/2))/den;
      return int(std::clamp<int64_t>(q,-256,256));
    };
    dx5[j]=scale5(mvx);dy5[j]=scale5(mvy);
    cover+=int(bool(dx5[j]||dy5[j]));
  }
  if(minDepth!=255){t[57]=minDepth;t[58]=maxDepth;t[59]=maxDepth-minDepth;t[60]=depSum;t[61]=depSum+5*a0;}
  t[62]=nMotion;t[63]=bi;t[64]=isIBC;t[65]=lic;t[66]=bcw;t[67]=refChange;
  t[68]=log2p(maxMotion);t[69]=log2p(motionSum);
  if(xhi>=xlo){
    t[70]=log2p(xhi-xlo);t[71]=log2p(yhi-ylo);t[72]=log2p((xhi-xlo)+(yhi-ylo));
    t[73]=log2p((xhi-xlo)+(yhi-ylo))+a0;
  }
  if (!other || !isLuma(part.chType) || !p->m_cs || !p->m_cs->slice)return;
  const auto get5=[](const auto&buf,int u,int v){
    return int(buf.buf[std::clamp(v,0,int(buf.height)-1)*buf.stride+std::clamp(u,0,int(buf.width)-1)]);
  };
  struct Moments5{
    unsigned sad=0,peak=0;int dc=0;
    int low=65535,high=-65535;
    void push(int d){
      sad+=std::abs(d);peak=std::max(peak,unsigned(std::abs(d)));
      dc+=d;low=std::min(low,d);high=std::max(high,d);
    }
    unsigned spread()const{return unsigned(high-low);}
    unsigned balance()const{return sad-unsigned(std::abs(dc));}
  };
  Moments5 cold,local,along,centre,source;
  int dif[16]{};unsigned variation=0,texture=0,edge0=0,edge1=0,close=0;
  for(int j=0;j<4;j++)for(int i=0;i<4;i++){
     const int sx=x+((w*(2*i+1))>>3),sy=y+((h*(2*j+1))>>3);
     const int g=(i>>1)+2*(j>>1);
     const int u=dx5[g],v0=dy5[g],s=v.buf[sy*v.stride+sx],s1=b1.buf[sy*b1.stride+sx];
     const int f=s-s1,idx=4*j+i;
     dif[idx]=f;
     if(i)edge0+=std::abs(f-dif[idx-1]);
     if(j)edge1+=std::abs(f-dif[idx-4]);
     close+=unsigned(std::abs(f)<=2);
     const bool displaced=u!=0||v0!=0;
     const int held=displaced?get5(v,sx+u,sy+v0):s;
     const int aligned=displaced?get5(b1,sx+u,sy+v0):s1;
     local.push(s-aligned);
     centre.push(s-((dx5[4]==u&&dy5[4]==v0)?aligned:get5(b1,sx+dx5[4],sy+dy5[4])));
     along.push(displaced?held-get5(b1,sx+2*u,sy+2*v0):f);
     source.push(held-s);
     variation+=std::abs(s-int(t[0]));
     texture+=std::abs(s1-int(t[0]));
     cold.push(f);
  }
  auto bits5=[](unsigned p5){return e10::bits(p5);};
  auto q5=[&](unsigned p5){return 6*bits5(p5)+160-qcode;};
  auto cmp5=[&](unsigned a5,unsigned b5){return 32+bits5(a5)-bits5(b5);};
  t[106]=cold.spread();t[107]=cold.balance();t[108]=std::abs(cold.dc);t[109]=close;
  t[110]=variation;t[111]=texture;t[112]=edge0;t[113]=edge1;
  t[114]=q5(edge0+edge1)+3*a0;t[115]=q5(cold.balance())+3*a0;
  t[116]=cmp5(cold.sad,cold.balance());t[117]=cmp5(edge0+edge1,variation);
  t[118]=cmp5(cold.spread(),cold.peak);t[119]=cmp5(variation,texture);
  t[120]=q5(variation)+3*a0;t[121]=cmp5(variation,cold.sad);
  t[122]=local.sad;t[123]=centre.sad;t[124]=along.sad;t[125]=source.sad;
  t[126]=local.peak;t[127]=along.peak;t[128]=local.balance();t[129]=along.balance();
  t[130]=local.spread();t[131]=along.spread();t[132]=cover;
  const unsigned best=std::min({local.sad,centre.sad,cold.sad});
  t[133]=cmp5(local.sad,cold.sad);t[134]=cmp5(along.sad,cold.sad);t[135]=cmp5(centre.sad,local.sad);
  t[136]=cmp5(source.sad,cold.sad);t[137]=cmp5(best,variation);
  t[138]=q5(local.sad)+3*a0;t[139]=q5(along.sad)+3*a0;t[140]=q5(best);
  t[141]=q5(best)+3*a0;t[142]=cmp5(local.peak,cold.peak);t[143]=cmp5(along.sad,local.sad);



}
#if JVET_BJUT_ATG_E10 == 1
void enterNode(State &s, const CodingStructure &cs, Partitioner &part, const bool (&)[6],
               const CodingUnit *, const CodingUnit *)
{
  if (!s.inter) return;
  if (!s.refs.ready) s.refs = selectReferences(*cs.slice);
  // At each coding node a single observation serves every subsequent bin.
  auto *t = s.texture9;
  std::fill_n(t + 74, 70, uint16_t(0));
  sampleBase(cs, part, s.refs, t, true, true, true);
  query6(s.refs.primary, part, t);
}
#else
// Finite support, QP and motion relative features. Slot 44..51 and 57..61 are free only in S3.
template<class U> inline void projectScale(U *p)
{
  if (!p[32]) return;
  unsigned a=p[36]-e10::bits(p[1]);
  unsigned spread=p[72], motion=p[68];
  p[44]=p[32]+3*a;
  p[45]=p[33]+3*a;
  p[46]=p[34]+3*a;
  p[47]=p[35]+3*a;
  p[48]=p[33]+6*spread;
  p[49]=p[33]+6*motion;
  p[50]=p[34]+256-int(p[33])-6*int(spread);
  p[51]=p[35]+256-int(p[33])-6*int(motion);
  p[57]=64+p[70]-p[71];
  p[58]=64+motion-spread;
  p[59]=p[32]+6*spread;
  p[60]=p[34]+6*spread;
  p[61]=p[34]+256-int(p[35]);
}


void enterNode(State& s,const CodingStructure&cs,Partitioner&part,
                      const bool (&canSpl)[6],const CodingUnit*left,const CodingUnit*above)
{
  splitView(s,cs,part,canSpl,left,above);
  if (uses(s.mode,S|F|P))readNeighbours(s.evidence,left,above,cs,part);
  auto *x=s.extra;
  std::fill_n(x,16,uint16_t(0));
  const auto &stack=part.getPartStack();
  if(stack.size()>1) {
    x[0]=unsigned(stack[stack.size()-2].split)+1;
    x[1]=stack[stack.size()-2].idx+1;
  }
  x[2]=part.currPartIdx()?unsigned(part.currPartLevel().firstSubPartSplit)+1:0;
  x[3]=part.currMtDepth;
  for(int j=0;j<2;j++){
    const auto *n=j?above:left;
    if(!n)continue;
    if(uses(s.mode,S)){
      x[4+2*j]=!CU::isInter(*n)?1:n->affine?2:n->geoFlag?3:n->mmvdMergeFlag?4:n->bmMergeFlag?5:6;
      if(CU::isInter(*n)&&n->mergeFlag&&!n->geoFlag&&!n->affine&&!n->mmvdMergeFlag)x[5+2*j]=1+std::min(int(n->mergeIdx),15);
    }
    if(!uses(s.mode,F)||n->skip||!n->firstTU||CU::isPLT(*n)) continue;
    const auto&tu=*n->firstTU;auto id=tu.blocks[COMP_Y].valid()?COMP_Y:COMP_Cb;
    const auto&r=tu.blocks[id];
    if(!r.valid()||!TU::getCbf(tu,id)||tu.mtsIdx[id]==MtsType::SKIP||unsigned(tu.lastPos[id])>=r.area())continue;
    const auto &q=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(r.width)][gp_sizeIdxInfo->idxFrom(r.height)][tu.lastPos[id]];
    x[8+2*j]=1+16*q.x/r.width;
    x[9+2*j]=1+16*q.y/r.height;
  }

  if (!uses(s.mode,V|R|M)) return;
  if (!s.refs.ready) s.refs = selectReferences(*cs.slice);
  auto*t=s.texture9;
  std::fill_n(t,144,uint16_t(0));
  if (uses(s.mode,V|M))sampleBase(cs,part,s.refs,t,true,true,uses(s.mode,M));
  if (uses(s.mode,R))query6(s.refs.primary,part,t);
  if (uses(s.mode,V|M))projectScale(t);
}
#endif
} // namespace e10
#endif
#endif
