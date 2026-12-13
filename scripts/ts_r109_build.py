#!/usr/bin/env python3
"""Compile the complementary-amplitude diagnostic without changing the signed R108 binary."""
import argparse
import json
from pathlib import Path
from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r108_build import patch

WORK=ROOT/'runs/ts_r109'


def both(raw,trace):
    src=patch(raw,trace)
    path=ROOT/'scripts/ts_r108_bounds.h'
    tag='    e.q=e.prior==2 && slope.up>slope.down ? TsBracketOdds::project(e.j,slope) : e.j;'
    header=insert_once(path.read_text(),tag,tag+r"""
    static const TsBracketOdds::Mass low={mass("HHI_R109_UP"),mass("HHI_R109_DOWN")};
    // Inside a CG these stored values are partial ranks. Their nonzero
    // indicators are exact at this scan position, the levels are not.
    const bool any=(c.posX(scan) && coeff[pos-1]!=0) || (c.posY(scan) && coeff[pos-c.width()]!=0);
    if (e.prior==0 && any && low.up<low.down) e.q=TsBracketOdds::project(e.j,low);
""")
    return insert_once(src,f'#include "{path}"',header.replace('#pragma once',''))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    dest=p.parse_args().work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=both,build=ROOT/'build/r102')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',ROOT/'scripts/ts_r108_bounds.h',ROOT/'scripts/ts_r108_build.py',
            Path(__file__),ROOT/'lean/TSPred/RankContrast.lean']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
