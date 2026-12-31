from create import *
def apply():
 para='TransformUnit &tu, Distortion &dist, PreTrListLuma &ptList, TCoeff &absSum'
 aux='''\n#if JVET_BJUT_DQ8
                                  , const Dq8::Word *dq8Word
#endif
                                  '''
 patch('Lib/EncoderLib/IntraSearch.h',[(para+');',para+aux+');')])
 def include(n):
    a='#include "'+n+'Search.h"'
    return a,a+'\n#if JVET_BJUT_DQ8\n#include "CommonLib/Dq8Retention.h"\n#endif'
 def cond(k,v):return (k,'#if JVET_BJUT_DQ8\n'+v+'\n#else\n'+k+'\n#endif')
 edits=[include('Intra'),(para+')\n{',para+aux+')\n{')]
 q='  m_pcTrQuant->quantNxN(tu, COMP_Y, qp, absSum, m_CABACEstimator->getCtx(), ptList.trCoeffs);'
 edits.append((q,'''#if JVET_BJUT_DQ8
  if (dq8Word)
    dq8Word->install(tu, absSum);
  else
#endif
  {
  '''+q+'''
  }'''))
 a='#if JVET_BJUT_TS_FIXED_PREDICTOR\n      const auto r8CuCtxEntry = cuCtx;'
 edits.append((a,'''#if JVET_BJUT_DQ8
      const Dq8::Word* dq8Word = nullptr;
      const auto oldMts = maxMtsType;
      const int oldInvalid = numMTSInvalid;
      const bool oldTested = transTested;
#endif
#if JVET_BJUT_TS_FIXED_PREDICTOR || JVET_BJUT_DQ8
      const auto r8CuCtxEntry = cuCtx;'''))
 edits.append(('#if JVET_BJUT_TS_FIXED_PREDICTOR\n        cuCtx = r8CuCtxEntry;','#if JVET_BJUT_TS_FIXED_PREDICTOR || JVET_BJUT_DQ8\n        cuCtx = r8CuCtxEntry;'))
 a='        valid = xIntraCodingTUBlockLuma(tu, singleDistTmpLuma, ptList, absSum);'
 edits.append(cond(a,a.replace('absSum);','absSum, dq8Word);')))
 a='      if (singleCostTmp < singleCost)\n      {\n        isLstBest      = true;'
 edits.append((a,'''#if JVET_BJUT_DQ8
      if (absSum > 0 && valid && trType != MtsType::SKIP && !tu.noResidual)
      {
        if (const auto* paths = m_pcTrQuant->getQuant()->retainedPaths())
        {
          // Each trial starts with the same CABAC context and transform-search gates.
          Dq8::rerank(*paths, singleCostTmp, [&](const Dq8::Word& trial) {
            m_CABACEstimator->getCtx() = ctxStart;
            maxMtsType = oldMts;
            numMTSInvalid = oldInvalid;
            transTested = oldTested;
            dq8Word = &trial;
            return evaluate();
          });
        }
      }
#endif
'''+a))
 patch('Lib/EncoderLib/IntraSearch.cpp',edits)
 edits=[include('Inter')]
 a='          const auto evaluate = [&]() -> double {\n            tu.mtsIdx[compID] = tr;'
 edits.append((a,'''#if JVET_BJUT_DQ8
          const Dq8::Word* dq8Word = nullptr;
#endif
'''+a))
 q='            m_pcTrQuant->quantNxN(tu, compID, cQP, currAbsSum, m_CABACEstimator->getCtx(), tl.trCoeffs);'
 edits.append((q,'''#if JVET_BJUT_DQ8
            if (dq8Word)
              dq8Word->install(tu, currAbsSum);
            else
#endif
            {
  '''+q+'''
            }'''))
 a='          if (isFirstTr && puiZeroDist) { *puiZeroDist += nonCoeffDist; }'
 edits.append((a,'''#if JVET_BJUT_DQ8
          // evaluate() restores ctxStart and compares the same zero-CBF alternative.
          if (compID == COMP_Y && tr != MtsType::SKIP && !tu.noResidual && currAbsSum > 0 && currCompCost < MAX_DOUBLE)
          {
            if (const auto* paths = m_pcTrQuant->getQuant()->retainedPaths())
            {
              Dq8::rerank(*paths, currCompCost, [&](const Dq8::Word& trial) {
                dq8Word = &trial;
                return evaluate();
              });
            }
          }
#endif
'''+a))
 patch('Lib/EncoderLib/InterSearch.cpp',edits)
if __name__=='__main__':apply()
