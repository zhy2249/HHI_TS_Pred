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

/** \file     BinDecoder.h
 *  \brief    Low level binary symbol writer
 */

#pragma once

#include "CommonLib/Contexts.h"
#if JVET_BJUT_ATG_E81
#include "CommonLib/AtgPath.h"
#include "CommonLib/Atg84Control.h"
#endif
#include "CommonLib/BitStream.h"
#include "tsaudit/BinTrace.h"

#if RExt__DECODER_DEBUG_BIT_STATISTICS
#include "CommonLib/CodingStatistics.h"
#endif

class BinDecoderBase : public Ctx, public BinBufferer
{
protected:
  template<class BinProbModel> BinDecoderBase(const BinProbModel *dummy);

public:
  ~BinDecoderBase() {}

public:
#if JVET_BJUT_ATG_E81
  AtgPath::State path;
#if JVET_BJUT_ATG_E82
  bool usePath82 = false;
#if JVET_BJUT_ATG_E84
  bool usePath84 = false;
#endif
#endif
  void setPathMode(unsigned mode)
  {
    CHECK(mode > (JVET_BJUT_ATG_E85 ? 6u+Atg85::profiles : JVET_BJUT_ATG_E83 ? 6u : 4u) || (mode && Ctx::NumberOfContexts != 1362), "Incompatible ATG context layout");
#if JVET_BJUT_ATG_E82
    const int version = AtgPath::decoderVersion();
    CHECK(version < 0, "Invalid E8.2 decoder implementation");
    usePath82 = (mode == 3 || mode >= 5) && version == 1;
#endif
#if JVET_BJUT_ATG_E84
    const int version84 = Atg84::requested();
    CHECK(version84 < 0, "Invalid E8.4 decoder implementation");
    usePath84 = usePath82 && mode == 5 && version84 == 1;
#endif
    path.mode = mode;
    path.start();
  }
#endif
  void init(InputBitstream *bitstream);
  void uninit();
  void start();
  void finish();
  void reset(int qp, int initId);
  void riceStatReset(int bitDepth, bool persistentRiceAdaptationEnabledFlag);
#if RExt__DECODER_DEBUG_BIT_STATISTICS
  void set(const CodingStatisticsClassType &type) { m_statisticsType = type; }
#endif

public:
  virtual unsigned decodeBin(unsigned ctxId) = 0;
  // Non-owning, TU-scoped diagnostic observer. Null has no state-copy cost.
  TsAudit::Native *tsAudit = nullptr;

public:
  unsigned decodeBinEP();
  unsigned decodeBinsEP(unsigned numBins);
  unsigned decodeRemAbsEP(unsigned goRicePar, unsigned cutoff, int maxLog2TrDynamicRange);
  unsigned decodeBinTrm();
  void     align();
  unsigned getNumBitsRead() { return m_bitstream->getNumBitsRead() + m_bitsNeeded; }

private:
  unsigned decodeAlignedBinsEP(unsigned numBins);

protected:
  InputBitstream *m_bitstream;
  uint32_t        m_range;
  uint32_t        m_value;
  int32_t         m_bitsNeeded;
#if RExt__DECODER_DEBUG_BIT_STATISTICS
  CodingStatisticsClassType m_statisticsType{ STATS__CABAC_BITS__OTHER }; // Store a value, never a caller-local address.
#endif
};

template<class BinProbModel> class TBinDecoder : public BinDecoderBase
{
public:
  TBinDecoder();
  ~TBinDecoder() {}

  unsigned decodeBin(unsigned ctxId);
  void     updateCtxs(BinStoreVector *bb) { m_ctx.updateCtxs(bb); };

private:
  CtxStore<BinProbModel> &m_ctx;
};

typedef TBinDecoder<BinProbModel_Std> BinDecoder_Std;
