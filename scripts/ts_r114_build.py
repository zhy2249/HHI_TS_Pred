#!/usr/bin/env python3
"""Add a spatial-only control, per-picture and per-layer skip mixtures to an isolated R109 mirror."""
import argparse
import json
from pathlib import Path
import re

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror

WORK=ROOT/'runs/ts_r114'


def patch(src,trace):
    logic=ROOT/'source/Lib/CommonLib/TsTemporal.h'
    raw=re.sub(r'^#include "(\w+.h)"',r'#include "CommonLib/\1"',logic.read_text(),flags=re.M)
    raw=raw.replace('#pragma once','')
    raw=insert_once(raw,'inline thread_local Stream active;',r"""
inline thread_local Stream active;
struct DirectionHistory
{
  int64_t picture[65][2]{};
  int64_t layer[12][2]{};
  int64_t biased[12][2]{};
  unsigned branch=0;
  DirectionHistory()
  {
    for (auto &scores : biased) scores[0]=scores[1]=5*32768;
    const char *v=std::getenv("HHI_R114_MODE");
    CHECK(!v || v[0]<'0' || v[0]>'3' || v[1],"R114 counterfactual branch");
    branch=unsigned(v[0]-'0');
  }
};
inline thread_local DirectionHistory direction;
""")
    original='  const unsigned value=emitRow(ctx,id,raw,row,emit);\n  if(band<5)'
    raw=insert_once(raw,original,r"""
  const auto poc=state.poc;
  const unsigned tid=active.cs->slice->m_uiTLayer;
  CHECK(poc<0 || poc>64 || tid>=6,"R114 requires a short RA window");
  const unsigned base=TsBracketOdds::edge(twoRow,id-Ctx::SkipFlag.Offset,state,region);
  const unsigned dir=unsigned(row>base);
  const unsigned key=unsigned((poc? (poc-1)/32 : 0)*6)+tid;
  auto &s=direction.picture[poc][dir];
  auto &t0=direction.layer[key][dir];
  auto &t1=direction.biased[key][dir];
  const unsigned p=TsTemporalOnline::combine(base,row,s);
  const unsigned x0=TsTemporalOnline::combine(base,row,t0);
  const unsigned x1=TsTemporalOnline::combine(base,row,t1);
  const unsigned q=direction.branch==0?base:direction.branch==1?p:direction.branch==2?x0:x1;
  TsWire::trace.offer(28,id,64*row+32,64*q+32);
  const unsigned value=emitRow(ctx,id,raw,row,emit);
  std::fprintf(stderr,"R114 %d %u %u %u %u %u %u %u %u %u %lld %lld %lld\n",
    poc,tid,twoRow,bracketRow,base,row,p,x0,x1,value,(long long)s,(long long)t0,(long long)t1);
  const int64_t change=Price::at(base,value)-Price::at(row,value);
  s=TsTemporalEvidence::advance(s,change);
  t0=TsTemporalEvidence::advance(t0,change);
  t1=TsTemporalEvidence::advance(t1,change);
  if(band<5)""")
    raw=insert_once(raw,'namespace TsTemporal\n{',trace+'\nnamespace TsTemporal\n{')
    return insert_once(src,'#include "CommonLib/TsTemporal.h"',raw)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    dest=p.parse_args().work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    compile_mirror(dest,suffix_offer=patch,build=ROOT/'build/r109')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',ROOT/'source/Lib/CommonLib/TsTemporal.h',Path(__file__),
            ROOT/'lean/TSPred/DirectionalBracket.lean',ROOT/'lean/TSPred/BracketBudget.lean']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
