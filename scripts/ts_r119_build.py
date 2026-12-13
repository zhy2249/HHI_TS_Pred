#!/usr/bin/env python3
"""Measure explicit TS flags under mode-conditioned charges on signed R114 decisions."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r118_build import patch as area

WORK=ROOT/'runs/ts_r119/mode'


def patch(src,trace):
    # k=0 is I slice, k=1 intra in non-I, k=2 other in non-I.
    return insert_once(area(src,trace),'const unsigned q=tab.rows[family][lw+lh][j];',
          '''const unsigned mode=cu.slice->isIntra()?0:CU::isIntra(cu)?1:2;
  const unsigned q=tab.rows[family][mode][j];''')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    dest=p.parse_args().work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=patch,build=ROOT/'build/r114')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',Path(__file__),ROOT/'scripts/ts_r118_build.py',
            ROOT/'source/Lib/CommonLib/UnitTools.cpp',ROOT/'source/Lib/DecoderLib/CABACReader.cpp']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
