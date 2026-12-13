#!/usr/bin/env python3
"""Rebuild the three-prediction TS shadow on R95's implementation of R92."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r99_build import patch

WORK=ROOT/'runs/ts_r101'


def mixed(raw,trace):
    src=patch(raw,trace)
    src=insert_once(src,'scripts/ts_r99_prefix.h','scripts/ts_r101_mix.h')
    src=insert_once(src,'TsR99::Prefix prefix;','TsR101::Prefix prefix;')
    tag='  PROFILER_SCOPE(1, g_timeProfiler, P_PARSE_CTU);'
    return insert_once(src,tag,tag+'\n  if (!ctuRsAddr) TsR101::gate.start(cs.picture->m_poc);')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    dest=p.parse_args().work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=mixed,build=ROOT/'build/r95')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',ROOT/'scripts/ts_r99_prefix.h',ROOT/'scripts/ts_r101_mix.h',
            Path(__file__),ROOT/'lean/TSPred/PrefixMixture.lean']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
