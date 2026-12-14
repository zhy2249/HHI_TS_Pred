#!/usr/bin/env python3
"""Capture the production shared transition score across the exact final skip updates."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,git,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r136_observe import patch as previous,MODEL as BORDER
from ts_r139_breaks import key,projection

WORK=ROOT/'runs/ts_r142'
REV='a692cee4c4fb0164fe53912f098a7919c8d9410c'
MODEL=ROOT/'docs/experiments/results/r139_breaks/first/identity.json'


def certificate():
    weights=json.loads(MODEL.read_text())['weights']
    exact=[projection(*weights[i],j) for i in (1,3) for j in range(512)]
    expected=[max(0,key(l,t,k)[1]) for k in range(3) for l in range(-1,4) for t in range(-1,4)]
    return '''  static_assert([] {
    constexpr int codes[75]={''' + ','.join(map(str,expected)) + '''};
    constexpr int rows[1024]={''' + ','.join(map(str,exact)) + '''};
    for(unsigned i=0;i<75;++i)
      if(codes[i]!=TsForcedBreak::counts[i]) return false;
    for(unsigned i=0;i<1024;++i)
      if(rows[i]!=TsForcedBreak::rows[i/512][i%512]) return false;
    return true;
  }(),"transition compression changed the trained table");
'''


def patch(lib,src,trace):
    src,live,extras=previous(lib,src,trace)
    def observe(text):
        tag='  const unsigned borderBase = row;'
        text=insert_once(text,tag,certificate()+'  const int64_t priorScore = state.borderScore;\n'+tag)
        text=insert_once(text,'const auto fee=Price::at(row,value)-Price::at(beforeBorder,value);',
                               'const auto fee=Price::at(borderBase,value)-Price::at(beforeBorder,value);')
        text=insert_once(text,'          beforeBorder,value,row,(long long)fee);',
                               '          beforeBorder,value,borderBase,(long long)fee);')
        tag='      Price::at(borderBase, value) - Price::at(borderFull, value));'
        return insert_once(text,tag,tag+r'''
  if (active.cs->sps->m_tsRaVersion>=142)
  {
    const int l=int(borderIndex%25/5)-1,t=int(borderIndex%5)-1;
    const unsigned m=TsForcedBreak::counts[borderIndex];
    const auto fee=Price::at(row,value)-Price::at(borderBase,value);
    std::fprintf(stderr,"R142_STATE %d %u %u %u %u %u %d %d %u %u %u %u %lld %lld %u %u %lld\n",
      state.poc,id,region.x,region.y,region.X-region.x,region.Y-region.y,l,t,unsigned(id-Ctx::SkipFlag.Offset),
      borderBase,m,borderFull,(long long)priorScore,(long long)state.borderScore,value,row,(long long)fee);
  }''')
    return src,live,[(name,observe(v) if name=='CABACReader' else v) for name,v in extras]


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK/'fixed')
    a=p.parse_args()
    dest=a.work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    if git('status','--porcelain','--','source') or git('rev-parse','HEAD:source')!=git('rev-parse',REV+':source'):
        raise ValueError('R142 sources required')
    compile_mirror(dest,build=a.base.resolve(),anchor_patch=patch)
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',Path(__file__),BORDER,MODEL,a.base.resolve()/'CMakeCache.txt',
        *(ROOT/f'scripts/ts_r{k}_observe.py' for k in (122,123,126,131,136)),
        ROOT/'scripts/ts_r96_fixed.py',ROOT/'scripts/ts_r139_breaks.py',
        *(ROOT/f'source/Lib/CommonLib/{h}.h' for h in
           ('TsTemporal','TsExposure','TsBracketOdds','TsTemporalHistory','TsBorderOdds','TsForcedBreak','TsTemporalEvidence'))]
    publish_text(dest/'build.json',json.dumps(dict(tree=git('rev-parse',REV+':source'),
        hashes={str(f):sha(f) for f in inputs}),indent=2)+'\n')
