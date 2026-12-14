#!/usr/bin/env python3
"""Run R131 on signed Current syntax and inspect the exact production state without a second RDO."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha,git
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r126_observe import patch as previous

WORK=ROOT/'runs/ts_r131'


def patch(lib,src,trace):
    src,live,extras=previous(lib,src,trace)
    def observe(text):
        tag='  if (active.cs->sps->m_tsRaVersion >= 131 && endpoint < 7 && n <= 1024)'
        text=insert_once(text,tag,'  const unsigned scaleInput = row;\n'+tag)
        tag='  const unsigned value=emitRow(ctx,id,raw,row,emit);\n#if JVET_BJUT_TS_R114'
        return insert_once(text,tag,r'''  const unsigned value=emitRow(ctx,id,raw,row,emit);
  if(active.cs->sps->m_tsRaVersion>=131)
  {
    unsigned distance=0,l=0,r=0;
    if(active.bracket.right)
    {
      distance=unsigned(state.poc-active.bracket.left->poc);
      l=TsBracketOdds::present(*active.bracket.left,region);
      r=TsBracketOdds::present(*active.bracket.right,region);
    }
    const auto weight=endpoint<7?state.endpoint[endpoint].weight:0;
    const auto moment=endpoint<7?state.endpoint[endpoint].moment:0;
    const auto delta=Price::at(row,value)-Price::at(scaleInput,value);
    std::fprintf(stderr,"R131_STATE %d %u %u %u %u %u %u %u %u %u %u %u %u %llu %llu %u %u %u %lld\n",
          state.poc,unsigned(active.cs->slice->m_uiTLayer),id,region.x,region.y,region.X-region.x,region.Y-region.y,
          distance,l,r,endpoint,unsigned(logArea),scaleInput,(unsigned long long)weight,(unsigned long long)moment,
          scaleInput,value,row,(long long)delta);
  }
#if JVET_BJUT_TS_R114''')
    return src,live,[(name,observe(v) if name=='CABACReader' else v) for name,v in extras]


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK/'fixed')
    a=p.parse_args()
    dest=a.work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    if git('status','--porcelain','--','source') or git('rev-parse','HEAD:source')!=git('rev-parse','65e17ae:source'):
        raise ValueError('R131 sources required')
    compile_mirror(dest,build=a.base.resolve(),anchor_patch=patch)
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',Path(__file__),a.base.resolve()/'CMakeCache.txt',
        *(ROOT/f'scripts/ts_r{k}_observe.py' for k in (122,123,126)),ROOT/'scripts/ts_r96_fixed.py',
        *(ROOT/f'source/Lib/CommonLib/{h}.h' for h in ('TsTemporal','TsExposure','TsBracketOdds','TsTemporalHistory'))]
    publish_text(dest/'build.json',json.dumps(dict(tree=git('rev-parse','HEAD:source'),
        hashes={str(f):sha(f) for f in inputs}),indent=2)+'\n')
