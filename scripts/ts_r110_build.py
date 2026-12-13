#!/usr/bin/env python3
"""Instrument R109 pass-two state recovery without touching the normative code."""
import argparse
import json
from pathlib import Path
from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror

WORK=ROOT/'runs/ts_r110'


def patch(src,trace):
    tag='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,tag,tag+'\n'+trace+f'\n#include "{ROOT}/scripts/ts_r110_pass.h"')
    tag='  int lastScanPosPass2 = -1;'
    src=insert_once(src,tag,tag+'\n  TsR110::Block partial;')
    tag='    cutoffVal      = 2;\n    for (int i = 0; i < numGtBins; i++)'
    src=insert_once(src,tag,'    partial.begin(cctx,coeff,scanPos,lastScanPosPass1);\n'+tag)
    tag='gt2Flag = m_binDecoder.decodeBin(cctx.greaterXCtxIdAbsTS(cutoffVal >> 1));'
    src=insert_once(src,tag,r"""gt2Flag = partial.observe(cctx,getCtx(),cctx.greaterXCtxIdAbsTS(cutoffVal >> 1),
                    unsigned(cutoffVal),[&](){return m_binDecoder.decodeBin(cctx.greaterXCtxIdAbsTS(cutoffVal >> 1));});""")
    tag='    lastScanPosPass2 = scanPos;'
    src=insert_once(src,tag,'    partial.end(cctx,int(tcoeff));\n'+tag)
    tag='  //===== set final coefficents =====\n  if(m_binDecoder.tsAudit)'
    return insert_once(src,tag,'  partial.validate(cctx,coeff);\n'+tag)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    dest=p.parse_args().work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=patch,build=ROOT/'build/r109')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',ROOT/'scripts/ts_r110_pass.h',Path(__file__),ROOT/'lean/TSPred/PassTwoRank.lean']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
