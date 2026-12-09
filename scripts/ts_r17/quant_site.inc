      if (priceR17)
      {
        const auto &unmapped = fracBits.getFracBitsArray(gt1CtxId);
        const int h = std::max(std::abs(rightPixel),std::abs(belowPixel));
        const int rank = cctx.deriveModCoeff(rightPixel,belowPixel,cLevel,false,action.predictor,action.protect);
        const auto bound = r17Decision.predictor;
        CHECK(multiAction || action.protect || (action.predictor>=0 && action.predictor!=h) ||
              (bound==TsR17::large && h<=1) || (bound==TsR17::small && h>1) || m_testedLevels>3,
              "R17 quantizer prefix or action");
        if (r17QuantProbe().visit(int(compID),bound,cctx.remRegBins>=8,lastCoeff,rank,
                                  unmapped.intBits[0]!=fracBitsGr1.intBits[0]))
        {
          const auto b = &R17QuantProbe::bits;
          std::printf("@R17Q %d %u %d %d %d %d %d %d %u %d %d %u %u %u %u %u %u %u %u %u "
                      "%" PRIu64 " %" PRIu64 " %d %" PRIu64 " %d",
                      int(pricedR17),unsigned(bound),cctx.remRegBins,std::abs(srcCoeff[blkPos]),
                      quantisationCoefficient,qBits,maxLog2TrDynamicRange,h,unsigned(goRiceParam),
                      int(extendedPrecision),int(lastCoeff),fracBitsSign.intBits[sign],
                      fracBitsSig.intBits[0],fracBitsSig.intBits[1],unmapped.intBits[0],unmapped.intBits[1],
                      fracBitsGr1.intBits[0],fracBitsGr1.intBits[1],fracBitsPar.intBits[0],fracBitsPar.intBits[1],
                      b(m_dLambda),b(errorScale),levelDouble,b(costCoeff0[scanPos]),m_testedLevels);
          for (int i=0;i<m_testedLevels;++i) { std::printf(" %u",coeffLevels[i]); }
          for (unsigned offset=1;offset<=4;++offset)
          {
            const auto &g=fracBits.getFracBitsArray(cctx.greaterXCtxIdAbsTS(offset));
            std::printf(" %u %u",g.intBits[0],g.intBits[1]);
          }
          std::printf(" %u %" PRIu64 " %" PRIu64 " %d\n",cLevel,b(costCoeff[scanPos]),b(costSig[scanPos]),numUsedCtxBins);
        }
      }
