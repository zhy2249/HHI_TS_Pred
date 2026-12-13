#!/usr/bin/env python3
"""Build a bounded shadow for post-first TS significance in the R92 decoder."""
from pathlib import Path
import argparse
import json

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror

WORK=ROOT/'runs/ts_r99'


def patch(src,trace):
    hook='#include "CommonLib/TsTemporal.h"'
    src=insert_once(src,hook,hook+'\n'+trace+f'\n#include "{ROOT}/scripts/ts_r99_prefix.h"')
    hook='void CABACReader::residual_coding_subblockTS(CoeffCodingContext &cctx, TCoeff *coeff, const int riceParam)\n{'
    src=insert_once(src,hook,hook+'\n  TsR99::Prefix prefix;')
    return insert_once(src,'[&]() { return m_binDecoder.decodeBin(sigCtxId); });',
        '''[&]() { return prefix.process(getCtx(),sigCtxId,nextSigPos-firstSigPos,numNonZero,
                                          [&]() { return m_binDecoder.decodeBin(sigCtxId); }); });''')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    a=p.parse_args()
    dest=a.work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=patch,build=ROOT/'build/r95')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',ROOT/'scripts/ts_r99_prefix.h',Path(__file__),ROOT/'lean/TSPred/PrefixInnovation.lean']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
