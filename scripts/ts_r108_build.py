#!/usr/bin/env python3
"""Compile the native rank-bound observer and an independent arithmetic branch."""
import argparse
import json
from pathlib import Path
from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror

WORK=ROOT/'runs/ts_r108'


def patch(src,trace):
    tag='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,tag,tag+'\n'+trace+f'\n#include "{ROOT}/scripts/ts_r108_bounds.h"')
    tag='  int lastScanPosPass2 = -1;'
    src=insert_once(src,tag,tag+'\n  TsR108::Group bounds;')
    tag='gt1Flag                 = m_binDecoder.decodeBin(gt1CtxId);'
    src=insert_once(src,tag,'gt1Flag = bounds.bin(cctx,coeff,getCtx(),gt1CtxId,nextSigPos,[&](){return m_binDecoder.decodeBin(gt1CtxId);});')
    tag='      coeff[blkPos] = (sign ? -1 : 1) * (TCoeff)(1 + parFlag + gt1Flag);'
    src=insert_once(src,tag,tag+'\n      bounds.save(cctx,nextSigPos,1,parFlag);')
    src=insert_once(src,'    lastScanPosPass1 = nextSigPos;', '    else bounds.save(cctx,nextSigPos,0,0);\n    lastScanPosPass1 = nextSigPos;')
    tag='        tcoeff = cctx.decDeriveModCoeff(rightPixel, belowPixel, tcoeff, prediction, protect);'
    src=insert_once(src,tag,'        bounds.beforeInverse(cctx,scanPos,lastScanPosPass1,int(tcoeff),prediction,protect);\n'+tag)
    tag='  //===== set final coefficents =====\n  if(m_binDecoder.tsAudit)'
    return insert_once(src,tag,'  bounds.finish(cctx,coeff);\n'+tag)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    dest=p.parse_args().work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=patch,build=ROOT/'build/r102')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',ROOT/'scripts/ts_r108_bounds.h',Path(__file__),ROOT/'lean/TSPred/RankBounds.lean']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
