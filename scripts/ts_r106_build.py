#!/usr/bin/env python3
"""Derive two shadow readers with shared source and fixed R102 syntax for R104 and R106."""
import argparse
import json
from pathlib import Path

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r85_point import load
from ts_r103_build import patch as original
from ts_r103_model import WORK as BASE
from ts_r104_overlap import WORK as OVERLAP
from ts_r106_layer import WORK


def patch(raw,trace,m,alt):
    src=original(raw,trace,m)
    loc='namespace TsR103\n{'
    table='\n'.join(f'  x[{g}][{n}]={z+1};' for g,n,z in alt['centres'])
    extra=f'#include "{ROOT}/scripts/ts_r106_divider.h"\n'+loc+r"""
constexpr auto overlapTable()
{
  std::array<std::array<uint16_t,1025>,7> x{};
@TABLE@
  return x;
}
inline constexpr auto means=overlapTable();
inline bool full()
{
  static const bool temporal=[](){
    const char *arg=std::getenv("HHI_R106_BRANCH");
    CHECK(!arg || (arg[0]!='0' && arg[0]!='1') || arg[1],"R106 diagnostic branch");
    return arg[0]=='1';
  }();
  return temporal;
}
""".replace('@TABLE@',table)
    src=insert_once(src,loc,extra)
    tag='  PROFILER_SCOPE(1, g_timeProfiler, P_PARSE_CTU);'
    src=insert_once(src,tag,tag+'\n  if (!ctuRsAddr) TsR106::state.enter(cs.picture->m_poc,cs.slice->m_uiTLayer);')
    src=insert_once(src,'  const int s=int(z)-int(c);',r"""
  const int baseScore=int(z)-int(c);
  const int lower=int((1024*(l+r>n ? l+r-n : 0)+n/2)/n);
  const int upper=int((1024*std::min(l,r)+n/2)/n);
  const int centre=int(means[g][n])-1;
  const int diff=centre<0 ? 0 : std::max(lower-centre,std::min(0,upper-centre));
  auto &state=TsR106::state;
  CHECK(state.poc!=a.current->poc,"incorrect layer reset");
  const int s=full()?baseScore:diff;
  const int64_t gain=full()?state.k:int64_t(@K@);""".replace('@K@',str(alt['k'])))
    src=insert_once(src,f"int64_t({m['k']})*s*(p*(1024-p))",'gain*s*(p*(1024-p))')
    tag='  const unsigned b=read();'
    src=insert_once(src,tag,tag+r"""
  state.record(baseScore,p,b);
  std::fprintf(stderr,"R106_B %d %u %d %lld %u %u %u\n",state.poc,state.tid,s,(long long)gain,j,b,q);""")
    return src


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,default=WORK)
    dest=p.parse_args().work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    m=load(BASE/'model.json')
    alt=load(OVERLAP/'model.json')
    if m['k']!=-958 or alt['k']!=-539:raise ValueError('different models')
    compile_mirror(dest,suffix_offer=lambda raw,trace:patch(raw,trace,m,alt),build=ROOT/'build/r102')
    sync_files(f for f in dest.iterdir() if f.is_file())
    inputs=[dest/'identity.json',BASE/'model.json',OVERLAP/'model.json',ROOT/'scripts/ts_r106_divider.h',
            ROOT/'scripts/ts_r103_build.py',Path(__file__),ROOT/'lean/TSPred/LayerDivider.lean']
    publish_text(dest/'build.json',json.dumps({str(k):sha(k) for k in inputs},indent=2)+'\n')
