#!/usr/bin/env python3
"""Relink the normal R85 writer to read the two skip prices on the same final decision.
The diagnostic records sums per CTU and never changes either search or CABAC probabilities.
"""
import argparse
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess

from ts_durable_result import publish_text, sync_files
from ts_r20_window import ROOT, sha, git
from ts_r80_rank import insert_once
from ts_r85_probe import AREA


def seal(dest,encoder,decoder,rev,extra):
    dest.mkdir(exist_ok=True,parents=True)
    progs={}
    for k,src in [('EncoderApp',encoder),('DecoderApp',decoder)]:
        dst=dest/k
        if not dst.exists():
            shutil.copy2(src,dst)
        if sha(dst)!=sha(src):
            raise ValueError('different archived program')
        progs[k]=sha(dst)
    sync_files(dest/k for k in progs)
    publish_text(dest/'identity.json',json.dumps(dict(revision=rev,tree=git('rev-parse',rev+':source'),
                 programs=progs,**extra),indent=2)+'\n')


def link_writer(src_root,base,out):
    temp=(src_root/'CommonLib/TsTemporal.h').read_text()
    temp=re.sub(r'^#include "(\w+.h)"',r'#include "CommonLib/\1"',temp,flags=re.M)
    tag='inline thread_local Stream active;'
    temp=insert_once(temp,tag,tag+"""
struct JPair
{
  uint64_t before=0, after=0, events=0, changed=0;
};
inline thread_local JPair paired;
""")
    hook='  const unsigned value=emitRow(ctx,id,raw,row,emit);'
    if temp.count(hook)!=2:
        raise ValueError('unexpected regular emission')
    temp=temp.replace(hook,hook+"""
  paired.before+=Price::at(twoRow,value);
  paired.after+=Price::at(row,value);
  paired.events++;
  paired.changed+=(row!=twoRow);""",1)
    header=out/'ObservedTemporal.h'
    publish_text(header,temp)
    flags=(base/'source/Lib/EncoderLib/CMakeFiles/EncoderLib.dir/flags.make').read_text().splitlines()
    cc=['c++']
    for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
        cc+=shlex.split(next(line.split('=',1)[1] for line in flags if line.startswith(k+' =')))
    if '-DJVET_BJUT_TS_R85=1' not in cc:
        raise ValueError('audit requires joint build')
    objects=[]
    for k in ('CABACWriter','EncSlice','EncLib'):
        src=(src_root/'EncoderLib'/(k+'.cpp')).read_text()
        src=insert_once(src,'#include "CommonLib/TsTemporal.h"',f'#include "{header}"')
        if k=='EncSlice':
            token='      m_pcCuEncoder->compressCtu(cs, ctuArea, ctuRsAddr, prevQP, currQP);'
            src=insert_once(src,token,r"""
      const auto oldD = cs.dist;
      const auto oldR = cs.fracBits;
"""+token+r"""
      CHECK(oldD>cs.dist || oldR>cs.fracBits, "non-monotone CTU accumulators");
      std::fprintf(stderr,"R85_SEARCH %d %u %llu %llu %.17g %.17g\n",
                   pic->m_poc,ctuRsAddr,(unsigned long long)(cs.dist-oldD),
                   (unsigned long long)(cs.fracBits-oldR),pRdCost->calcRdCost(0,1),
                   pRdCost->calcRdCost(cs.fracBits-oldR,cs.dist-oldD));""")
            token='      TsTemporal::CtuScope syntax(cs,ctuRsAddr);'
            src=insert_once(src,token,token+'\n      TsTemporal::paired={};')
            token='      syntax.complete=true;'
            src=insert_once(src,token,token+r"""
      const auto &p=TsTemporal::paired;
      std::fprintf(stderr,"R85_FINAL %d %u %llu %llu %llu %llu %.17g %.17g\n",
                   pic->m_poc,ctuRsAddr,(unsigned long long)p.events,(unsigned long long)p.changed,
                   (unsigned long long)p.before,(unsigned long long)p.after,
                   m_pcRdCost->calcRdCost(p.before,0),m_pcRdCost->calcRdCost(p.after,0));""")
        cpp=out/(k+'.cpp')
        publish_text(cpp,src)
        obj=cpp.with_suffix('.o')
        subprocess.run([*cc,'-c',str(cpp),'-o',str(obj)],cwd=base,check=True)
        objects.append(str(obj))
    app=base/'source/App/EncoderApp'
    link=shlex.split((app/'CMakeFiles/EncoderApp.dir/link.txt').read_text())
    i=link.index('-o')
    link[i+1]=str(out/'EncoderApp')
    link[i:i]=objects
    subprocess.run(link,cwd=app,check=True)
    return out/'EncoderApp'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',type=Path,default=ROOT/'build/r85')
    p.add_argument('--dest',type=Path,default=AREA/'native')
    p.add_argument('--audit',action='store_true')
    p.add_argument('--revision',required=True)
    a=p.parse_args()
    rev=git('rev-parse',a.revision+'^{commit}')
    if git('status','--porcelain','--','source') or git('rev-parse','HEAD:source')!=git('rev-parse',rev+':source'):
        raise ValueError('source not at recorded revision')
    base=a.build.resolve()
    root=ROOT/'source/Lib'
    encoder=base/'bin/EncoderApp'
    if a.audit:
        work=AREA/('writer_'+rev[:10])
        work.mkdir(exist_ok=True)
        encoder=link_writer(root,base,work)
    seal(a.dest.resolve(),encoder,base/'bin/DecoderApp',rev,dict(audit=a.audit,
         cmake_cache=sha(base/'CMakeCache.txt'),temporal=sha(root/'CommonLib/TsTemporal.h'),
         masses=sha(root/'CommonLib/TsBracketMass.h'),script=sha(Path(__file__))))


if __name__=='__main__':
    main()
