#!/usr/bin/env python3
"""Capture the signed R136 production input, masks and output. Keep the R131 signature on the prior row."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,git,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r131_observe import patch as prior

WORK=ROOT/'runs/ts_r136'
REV='5eb497b28b9076a0c1ddf7d509bc986f055d7715'
MODEL=ROOT/'docs/experiments/results/r135_joint/c9/identity.json'


def certificate():
    values=json.loads(MODEL.read_text())['tables']['joint']
    if len(values)!=75 or any(type(v)!=int or abs(v)>2**22 for v in values):
        raise ValueError('invalid frozen tilt')
    return '''  static_assert([] {
    constexpr int expected[75]={''' + ','.join(map(str,values)) + '''};
    for(unsigned i=0;i<75;++i)
      if (expected[i] != (i<50 ? TsBorderOdds::table[i] : 0)) return false;
    return true;
  }(),"border projection table differs from the signed integer model");
'''


def patch(lib,src,trace):
    src,live,extras=prior(lib,src,trace)
    def observe(text):
        tag='  if (active.cs->sps->m_tsRaVersion >= 136)'
        text=insert_once(text,tag,certificate()+'  const unsigned beforeBorder = row;\n'+tag)
        text=insert_once(text,'const auto delta=Price::at(row,value)-Price::at(scaleInput,value);',
                              'const auto delta=Price::at(beforeBorder,value)-Price::at(scaleInput,value);')
        tag='          scaleInput,value,row,(long long)delta);'
        return insert_once(text,tag,r'''          scaleInput,value,beforeBorder,(long long)delta);
    if(active.cs->sps->m_tsRaVersion>=136)
    {
      const auto k=id-Ctx::SkipFlag.Offset;
      const unsigned code=TsBorderOdds::index(state,region,k);
      CHECK(k>2 || code>=75,"invalid border index");
      const int a=int(code%25/5)-1, b=int(code%5)-1;
      const auto fee=Price::at(row,value)-Price::at(beforeBorder,value);
      std::fprintf(stderr,"R136_STATE %d %u %u %u %u %u %d %d %u %u %u %u %lld\n",
          state.poc,id,region.x,region.y,region.X-region.x,region.Y-region.y,a,b,unsigned(k),
          beforeBorder,value,row,(long long)fee);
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
        raise ValueError('R136 sources required')
    compile_mirror(dest,build=a.base.resolve(),anchor_patch=patch)
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',Path(__file__),MODEL,a.base.resolve()/'CMakeCache.txt',
        *(ROOT/f'scripts/ts_r{k}_observe.py' for k in (122,123,126,131)),ROOT/'scripts/ts_r96_fixed.py',
        *(ROOT/f'source/Lib/CommonLib/{h}.h' for h in
           ('TsTemporal','TsExposure','TsBracketOdds','TsTemporalHistory','TsBorderOdds'))]
    publish_text(dest/'build.json',json.dumps(dict(tree=git('rev-parse',REV+':source'),
        hashes={str(f):sha(f) for f in inputs}),indent=2)+'\n')
