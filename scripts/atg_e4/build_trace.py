"""Make an independent record of the native HHI decoder's actual bin transitions."""
import argparse
import json
from pathlib import Path
import shlex
import subprocess

from archive import ROOT,sha

def build(base,out):
    src=ROOT/'source/Lib/DecoderLib/BinDecoder.cpp'
    code=src.read_text()
    def insert(anchor,extra):
        nonlocal code
        if code.count(anchor)!=1:raise ValueError(anchor)
        code=code.replace(anchor,anchor+'\n'+extra)
    insert('#include "BinDecoder.h"','#include "adapter.hpp"')
    insert('void BinDecoderBase::start()\n{','  CHECK(geom::begin(m_bitstream->getFifo()),"capture only");')
    insert('void BinDecoderBase::finish()\n{','  CHECK(geom::end(),"capture only");')
    for x,c in [('bin','1'),('value','numBins'),('bins','numBins')]:
        insert(f'if (tsAudit) {{ tsAudit->ep({x},{c}); }}',f'  geom::recordEP({x},{c});')
    insert('unsigned BinDecoderBase::decodeBinTrm()\n{','''#if JVET_BJUT_ATG_E4 == 5
  if(m_e4Depth==5) {
    geom::recordTerm(1,m_range);
    if(geom::mode)geom::events.back().lps=32;
  }
#endif''')
    insert('  m_range -= 2;', '  geom::recordTerm(m_value >= (m_range << 7),m_range+2);')
    insert('void BinDecoderBase::align()\n{','  geom::unsupported();')
    insert('  unsigned bin = used >> 8;',
           '  geom::record(ctxId,probModel.state(),bin ^ unsigned(m_value >= ((m_range-lpsRange)<<7)),m_range,lpsRange);')
    out.mkdir(parents=True,exist_ok=True)
    patch=out/'Audit.cpp'
    patch.write_text(code)
    db=json.loads((base/'compile_commands.json').read_text())
    cmd=shlex.split(next(e['command'] for e in db if e['file']==str(src) and 'CMakeFiles/DecoderLib.dir/' in e['command']))
    obj=out/'Audit.o'
    subprocess.run(cmd[:cmd.index('-o')]+['-I'+str(Path(__file__).resolve().parent/'support'),'-c',patch,'-o',obj],check=True)
    app=base/'source/App/DecoderApp'
    link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    link[link.index('-o')+1]=str(out/'DecoderTrace')
    link.insert(1,str(obj))
    subprocess.run(link,cwd=app,check=True)
    print(sha(out/'DecoderTrace'))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--base',type=Path,default=ROOT/'build/atg_e4-on')
    p.add_argument('--out',type=Path,default=ROOT/'runs/atg_e4_20261214')
    args=p.parse_args()
    build(args.base.resolve(),args.out.resolve())
