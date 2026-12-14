#!/usr/bin/env python3
"""Capture the exact R123 pre-row and production R126 packed table result for every eligible CBF."""
import argparse
import json
from pathlib import Path
from ts_r20_window import ROOT,sha,git
from ts_durable_result import publish_text,sync_files
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r123_observe import patch as prior

WORK=ROOT/'runs/ts_r126'


def patch(lib,src,trace):
    src,live,extra=prior(lib,src,trace)
    start='    if (active.cs->sps->m_tsRaVersion >= 126 && TsStrongDelta::enabled[group])'
    point='    y = emitRow(ctx, id, base, row, emit);'
    observation=point+r'''
    if (active.cs->sps->m_tsRaVersion >= 126)
    {
      const auto r = active.sites(a);
      const auto &pic = *active.current;
      const bool available = r.x && r.y && r.size();
      const unsigned l = available ? pic.level[r.y * pic.stride + r.x - 1] : 0;
      const unsigned t = available ? pic.level[(r.y - 1) * pic.stride + r.x] : 0;
      const unsigned s = TsStrongNeighbour::slot(c,l,t);
      const unsigned old = TsCausalGate::evidence(pic,r,c==0?1:2);
      std::fprintf(stderr,"R126_STATE %d %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u\n",
            pic.poc,c,unit.seen,group,unsigned(a.x),unsigned(a.y),unsigned(a.width),unsigned(a.height),
            pic.width,pic.height,r.x,r.y,r.X,r.Y,l,t,s,old,priorRow,y,row);
    }'''
    def record(text):
        text=insert_once(text,start,'    const unsigned priorRow = row;\n'+start)
        return insert_once(text,point,observation)
    return src,live,[(k,record(v) if k=='CABACReader' else v) for k,v in extra]


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK/'fixed')
    a=p.parse_args()
    dest=a.work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    if git('status','--porcelain','--','source') or git('rev-parse','HEAD:source')!=git('rev-parse','de2720b:source'):
        raise ValueError('R126 sources required')
    compile_mirror(dest,build=a.base.resolve(),anchor_patch=patch)
    sync_files(x for x in dest.iterdir() if x.is_file())
    inputs=[Path(__file__),dest/'identity.json',a.base.resolve()/'CMakeCache.txt',
             ROOT/'scripts/ts_r96_fixed.py',ROOT/'scripts/ts_r122_observe.py',ROOT/'scripts/ts_r123_observe.py',
             ROOT/'source/Lib/CommonLib/TsStrongNeighbour.h',ROOT/'source/Lib/CommonLib/TsStrongDelta.h',
             ROOT/'source/Lib/CommonLib/TsTemporal.h']
    publish_text(dest/'build.json',json.dumps(dict(tree=git('rev-parse','HEAD:source'),
           hashes={str(x):sha(x) for x in inputs}),indent=2)+'\n')
