#!/usr/bin/env python3
"""Fit the ordered group-level survival odds. Reuse the independent coefficient-level solver."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text
from ts_r20_results import write_csv
from ts_r20_window import ROOT,sha
from ts_r85_fit import TRAIN
from ts_r85_point import load
from ts_r87_pool import fit,proof
from ts_r89_probe import WORK,read

MODEL=ROOT/'docs/experiments/results/r89_group/fit/identity.json'


def compact(model):
    unique=[]
    ids=[]
    for p in model['pools']:
        if p not in unique:
            unique.append(p)
        ids.append(unique.index(p))
    if [unique[i] for i in ids]!=model['pools']:
        raise ValueError('pooled mass mismatch')
    return unique,ids


def emit(model):
    pairs,ids=compact(model)
    return """#pragma once
// Equal isotonic blocks share one lookup table. Only the 63 class indices
// depend on the distance to the inferred last group.
#include "TsBracketOdds.h"
namespace TsGroupOdds
{
inline constexpr std::array<TsBracketOdds::Mass, """+str(len(pairs))+"""> masses = {{
"""+',\n'.join('  { '+str(a)+', '+str(b)+' }' for a,b in pairs)+"""
}};
inline constexpr std::array<uint8_t, 63> pool = {
"""+',\n'.join('  '+', '.join(map(str,ids[i:i+16])) for i in range(0,len(ids),16))+"""
};
constexpr bool valid()
{
  for (const auto &m : masses)
    if (!m.up || !m.down || m.up >= (UINT64_C(1) << 40) || m.down >= (UINT64_C(1) << 40))
      return false;
  for (auto i : pool)
    if (i >= masses.size())
      return false;
  return true;
}
static_assert(valid(), "invalid TS group table");
constexpr auto corrections()
{
  std::array<std::array<uint16_t, 512>, masses.size()> table{};
  for (unsigned i = 0; i < masses.size(); ++i)
    for (unsigned j = 0; j < 512; ++j)
      table[i][j] = TsBracketOdds::project(j, masses[i]);
  return table;
}
inline constexpr auto rows = corrections();
}
"""


def evaluate(names,out,freeze):
    hist={n:{(0,k,j):v for (k,j),v in read(n)[0].items()} for n in names}
    model=fit(hist.values(),0,63) if freeze else load(MODEL)['model']
    checker='CheckGroupSurvival.lean'
    rows,cert=proof(0,model,hist,freeze,checker)
    certs=[cert]
    out.mkdir(exist_ok=True,parents=True)
    if freeze:
        leave=[]
        for i,name in enumerate(names):
            fitted=fit([hist[names[1-i]]],0,63)
            v,c=proof(0,fitted,{name:hist[name]},False,checker)
            leave.extend(v);certs.append(dict(omitted=name,**c))
        write_csv(out/'omit.csv',leave)
        publish_text(ROOT/'source/Lib/CommonLib/TsGroupOdds.h',emit(model))
    write_csv(out/'points.csv',rows)
    publish_text(out/'identity.json',json.dumps(dict(training=TRAIN,freeze=freeze,model=model,
                 checks=certs,observer={n:sha(WORK/'data'/n/'ok.json') for n in names},
                 checker=sha(ROOT/'lean'/checker),proof=sha(ROOT/'lean/TSPred/GroupSurvival.lean')),
                 indent=2)+'\n')
    for row in rows:
        print(row['name'],row['eligible'],round(row['pooled_delta_q15']/32768,3))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['freeze','test'])
    p.add_argument('names',nargs='*')
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    if a.mode=='freeze':
        evaluate(TRAIN,a.out or MODEL.parent,True)
    else:
        if not a.names or not a.out or set(a.names)&set(TRAIN):
            p.error('use independent test windows and new output')
        evaluate(a.names,a.out,False)
