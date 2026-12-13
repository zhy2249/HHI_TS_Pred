#!/usr/bin/env python3
"""Add exposure and causal evidence to the explicit support probe, retaining all R114 bins."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r120_build import patch as root

WORK=ROOT/'runs/ts_r121/shape'


def patch(src,trace):
    src=root(src,trace)
    src=insert_once(src,'  unsigned rows[2][11][512];',
       '  unsigned adaptive=0;\n  unsigned rows[2][6][11][512];')
    src=insert_once(src,'    for (auto &channel : rows) for (auto &level : channel) for (auto &p : level)',
       '''    CHECK(!(in>>adaptive) || adaptive>1,"wrong support strategy");
    for (auto &channel : rows) for (auto &stage : channel) for (auto &level : stage) for (auto &p : level)''')
    src=insert_once(src,'  const TransformUnit *tu=nullptr;',
       '''  std::array<std::array<int64_t,6>,2> scores{};
  int lastPoc=-1;
  const TransformUnit *tu=nullptr;''')
    src=insert_once(src,'    const unsigned q=tab.rows[f][k][j];',
       '''    const int poc=TsTemporal::active.current->poc;
    if(lastPoc!=poc){scores={};lastPoc=poc;}
    const unsigned area=k?floorLog2(a.width)+floorLog2(a.height):0;
    CHECK(area>10,"unregistered TS component area");
    const unsigned child=tab.rows[f][k][area][j];
    int64_t &s=scores[f][k];
    const unsigned q=tab.adaptive && k?TsTemporalOnline::combine(j,child,s):child;''')
    src=insert_once(src,'    if(c) prior|=y;',
       '''    if(tab.adaptive && k)
      s=TsTemporalEvidence::advance(s,TsTemporal::Price::at(j,y)-TsTemporal::Price::at(child,y));
    if(c) prior|=y;''')
    return src


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    dest=p.parse_args().work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=patch,build=ROOT/'build/r114')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',Path(__file__),ROOT/'scripts/ts_r120_build.py',ROOT/'scripts/ts_r118_build.py',
            ROOT/'source/Lib/CommonLib/UnitTools.cpp',ROOT/'source/Lib/DecoderLib/CABACReader.cpp']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
