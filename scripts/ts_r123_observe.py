#!/usr/bin/env python3
"""Trace the R123 production centroid after each eligible dual-tree chroma event."""
import argparse
import json
from pathlib import Path
from ts_r20_window import ROOT,sha,git
from ts_durable_result import publish_text,sync_files
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r122_observe import patch as exposure

WORK=ROOT/'runs/ts_r123'


def patch(lib,src,trace):
    src,live,extra=exposure(lib,src,trace)
    point='    y = emitRow(ctx, id, base, row, emit);'
    observation=point+r'''
    if(group>=11 && active.cs->sps->m_tsRaVersion>=123 && CS::isDualITree(*active.cs))
    {
      const auto &center=active.current->survival[group-11][x/64];
      std::fprintf(stderr,"R123_STATE %d %u %u %u %u %u %u %llu %llu\n",
          active.current->poc,group,x/64,areaRow,row,y,unit.seen,
          (unsigned long long)center.weight,(unsigned long long)center.moment);
    }'''
    return src,live,[(k,insert_once(v,point,observation) if k=='CABACReader' else v) for k,v in extra]


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK/'fixed')
    args=p.parse_args()
    dest=args.work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    if git('status','--porcelain','--','source'):raise ValueError('source has uncommitted changes')
    compile_mirror(dest,build=args.base.resolve(),anchor_patch=patch)
    sync_files(x for x in dest.iterdir() if x.is_file())
    inputs=[Path(__file__),dest/'identity.json',args.base.resolve()/'CMakeCache.txt',
             ROOT/'scripts/ts_r96_fixed.py',ROOT/'scripts/ts_r122_observe.py',
             ROOT/'source/Lib/CommonLib/TsExposure.h',ROOT/'source/Lib/CommonLib/TsTemporal.h']
    publish_text(dest/'build.json',json.dumps(dict(tree=git('rev-parse','HEAD:source'),
           hashes={str(x):sha(x) for x in inputs}),indent=2)+'\n')
