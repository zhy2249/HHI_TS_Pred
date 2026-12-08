// Replay signed quantized blocks through native TS syntax. Stdout is consumed by Lean.
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Rom.h"
#include "DecoderLib/CABACReader.h"
#include "DecoderLib/tsaudit/BinTrace.h"
#include "EncoderLib/CABACWriter.h"
#include <iostream>
#include <vector>

int main()
{
  using namespace TsFixedPrediction;
  CHECK(!r16(mode()), "Select an R16 policy for replay");
  CHECK(mode() == r16MinimaxSparseMin || mode() == r16PpsMinimaxReject, "Use decoded CG entry cost tables for R16-13/14");
  initROM();
  XuPool pool;
  CodingStructure cs(pool);
  SPS sps;
  PPS pps;
  Slice slice;
  cs.sps = &sps;
  cs.pps = &pps;
  cs.slice = &slice;
  slice.m_sps = &sps;
  slice.m_pps = &pps;
  sps.m_dualITree = false;
  sps.m_bitDepths[ChannelType::LUMA] = sps.m_bitDepths[ChannelType::CHROMA] = 10;
  int w, h, component, qp, rice, bd, tsrcOff, ts, cuMode, intraSlice;
  unsigned blocks = 0;
  while (std::cin >> w >> h >> component >> qp >> rice >> bd >> tsrcOff >> ts >> cuMode >> intraSlice)
  {
    if (mode() == r16Pps32) { CHECK(!(std::cin >> pps.m_picInitQPMinus26), "Missing PPS initial QP delta"); }
    CHECK(w < 2 || h < 2 || w > 32 || h > 32 || (w & (w-1)) || (h & (h-1)) ||
          component < 0 || component > 2 || bd < 0 || bd > 2 || rice < 1 || rice > 8 ||
          cuMode < MODE_INTER || cuMode >= NUMBER_OF_PREDICTION_MODES, "Invalid fixture");
    const auto comp = CompID(component);
    const int scale = isLuma(comp) ? 1 : 2;
    const Area area(0, 0, w*scale, h*scale);
    CodingUnit cu(ChromaFormat::_420, area);
    TransformUnit tu(ChromaFormat::_420, area);
    cu.cs = &cs;
    cu.slice = &slice;
    cu.qp = qp;
    cu.predMode = PredMode(cuMode);
    cu.bdpcmMode[isLuma(comp) ? 0 : 1] = BdpcmMode(bd);
    tu.cs = &cs;
    tu.cu = &cu;
    tu.mtsIdx[comp] = ts ? MtsType::SKIP : MtsType::DCT2_DCT2;
    slice.m_tsResidualCodingDisabledFlag = tsrcOff;
    slice.m_eSliceType = intraSlice ? I_SLICE : B_SLICE;
    slice.m_tsrcIndex = rice-1;
    sps.m_spsRangeExtension.m_tsrcRicePresentFlag = true;
    CoeffCodingContext enc(tu, comp, false, BdpcmMode(bd)), dec(tu, comp, false, BdpcmMode(bd));
    enc.remRegBins = dec.remRegBins = (w*h*7) >> 2;
    std::vector<TCoeff> q(w*h), decoded(w*h), prefix(w*h, 197);
    std::vector<int> scanRank(w*h), cutoff(w*h, 0);
    for (int k = 0; k < w*h; ++k)
    {
      CHECK(!(std::cin >> q[k]) || q[k] < enc.minCoeff() || q[k] > enc.maxCoeff(), "Invalid source level");
      scanRank[enc.blockPos(k)] = k;
    }
    const bool syntax = ts && !tsrcOff;
    std::vector<int> endBudget;
    if (syntax)
    {
      CHECK(std::none_of(q.begin(), q.end(), [](int a){ return a != 0; }), "Native TS syntax requires CBF");
      OutputBitstream bits;
      BinEncoder_Std bins;
      CABACWriter writer(bins, nullptr);
      writer.initBitstream(&bits);
      bins.reset(qp, slice.m_eSliceType);
      for (int g = 0; g <= enc.lastSubSet(); ++g)
      {
        enc.initSubblock(g);
        for (int s = enc.minSubPos(); s <= enc.maxSubPos(); ++s)
          if (q[enc.blockPos(s)]) { enc.setSigGroup(); break; }
        unsigned riceBits[8]{};
        writer.residual_coding_subblockTS(enc, q.data(), riceBits, rice, false);
        endBudget.push_back(enc.remRegBins);
      }
      bins.encodeBinTrm(1);
      bins.finish();
      bits.writeByteAlignment();
      InputBitstream input;
      input.getFifo() = bits.getFifo();
      BinDecoder_Std binDec;
      TsAudit::Native trace;
      binDec.tsAudit = &trace;
      CABACReader reader(binDec, nullptr);
      reader.initBitstream(&input);
      binDec.reset(qp, slice.m_eSliceType);
      for (int g = 0; g <= dec.lastSubSet(); ++g)
      {
        dec.initSubblock(g);
        trace.paths.push_back({});
        reader.residual_coding_subblockTS(dec, decoded.data(), rice);
        CHECK(dec.remRegBins != endBudget[g], "Encoder/decoder bin budgets differ");
        for (int s = dec.minSubPos(); s <= dec.maxSubPos(); ++s)
        {
          const auto &path = trace.paths.back();
          cutoff[s] = !dec.isSigGroup() ? -1 : s <= path.p2 ? 10 : s <= path.p1 ? 2 : 0;
        }
      }
      CHECK(binDec.decodeBinTrm() != 1 || q != decoded, "Native signed reconstruction mismatch");
      binDec.finish();
    }
    std::cout << "T " << w << ' ' << h << ' ' << mode()-132 << ' ' << bd << ' ' << tsrcOff << ' ' << ts
              << ' ' << component << ' ' << (1 << enc.log2CGSize()) << ' ' << cuMode;
    if (mode() == r16Pps32) { std::cout << ' ' << pps.m_picInitQPMinus26; }
    std::cout << '\n';
    for (int s = 0; s < w*h; ++s)
    {
      const int pos = enc.blockPos(s), x = pos % w, y = pos / w;
      const auto earlier = [&](int dx, int dy) {
        if (x >= dx && y >= dy) { CHECK(scanRank[pos-dx-dy*w] >= s, "Noncausal native scan"); }
      };
      earlier(1,0); earlier(0,1); earlier(1,1); earlier(2,0); earlier(0,2);
      const auto action = enc.magnitudeActionTS(s, q.data());
      const auto partial = dec.magnitudeActionTS(s, prefix.data());
      CHECK(action.predictor != partial.predictor || action.protect != partial.protect, "Unavailable decoder input");
      int l, u;
      enc.neighTS(l, u, s, q.data());
      const int p = action.predictor < 0 ? std::max(std::abs(l),std::abs(u)) : action.predictor;
      const auto trial = enc.r16ActionTS(mode(), s, q.data(), true);
      const int qpPred = trial.predictor < 0 ? std::max(std::abs(l),std::abs(u)) : trial.predictor;
      const bool identity = bd || cutoff[s] <= 0;
      const int m = enc.deriveModCoeff(l,u,std::abs(q[pos]),identity,action.predictor,action.protect);
      const int a = identity ? m : dec.decDeriveModCoeff(l,u,m,partial.predictor,partial.protect);
      CHECK(a != std::abs(q[pos]), "Native inverse mismatch");
      std::cout << "C " << pos << ' ' << q[pos] << ' ' << p << ' ' << action.protect << ' ' << cutoff[s] << ' ' << m << ' ' << a
                << ' ' << qpPred << ' ' << trial.protect << '\n';
      prefix[pos] = a;
      const int groupSize = 1 << enc.log2CGSize();
      if (syntax && (s + 1) % groupSize == 0)
      {
        const int group = s / groupSize;
        std::cout << "G " << group << ' ' << endBudget[group] << '\n';
      }
    }
    ++blocks;
  }
  CHECK(!std::cin.eof() || !blocks, "Empty or malformed R16 replay");
  destroyROM();
}
