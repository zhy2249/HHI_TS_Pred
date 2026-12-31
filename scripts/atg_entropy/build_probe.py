"""Recompile only the entropy interface and link against a matching HHI build."""
import argparse
import hashlib
import json
from pathlib import Path
import shlex
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PIN = '931f6cba521279255a6f7d94c48d39ed52982148'


def build(base, out):
    src = ROOT / 'source/Lib/DecoderLib/BinDecoder.cpp'
    original = src.read_bytes()
    pin = subprocess.check_output(['git', 'show', PIN+':'+str(src.relative_to(ROOT))], cwd=ROOT)
    if original != pin:
        raise ValueError('BinDecoder.cpp differs from the pinned source')
    code = original.decode('utf-8')

    def after(token, text):
        nonlocal code
        if code.count(token) != 1:
            raise ValueError('unrecognized interface: '+token)
        code = code.replace(token, token+'\n'+text)

    after('#include "BinDecoder.h"', '#include "adapter.hpp"')
    after('void BinDecoderBase::start()\n{', '''  if (geom::begin(m_bitstream->getFifo())) {
    m_range=510; m_value=0; m_bitsNeeded=0;
    while(m_bitstream->getNumBitsLeft()) m_bitstream->readByte();
    return;
  }''')
    after('void BinDecoderBase::finish()\n{','  if(geom::end()) return;')
    after('unsigned BinDecoderBase::decodeBinEP()\n{','  if(geom::reading()) return geom::ep(1);')
    after('unsigned BinDecoderBase::decodeBinsEP(unsigned numBins)\n{',
          '  if(geom::reading()) return geom::ep(numBins);')
    for value,count in [('bin','1'),('value','numBins'),('bins','numBins')]:
        after('if (tsAudit) { tsAudit->ep('+value+','+count+'); }',
              '  geom::recordEP('+value+','+count+');')
    after('unsigned BinDecoderBase::decodeBinTrm()\n{',
          '  if(geom::reading()) return geom::term();')
    after('  m_range -= 2;', '  geom::recordTerm(m_value >= (m_range << 7),m_range+2);')
    after('void BinDecoderBase::align()\n{','  geom::unsupported();')
    after('BinProbModel &probModel = m_ctx[ctxId];',
          '''  if (geom::reading()) {
    unsigned b=geom::readBin(ctxId,probModel.state());
    probModel.update(b);
    m_binBuffer.addBin(b,ctxId);
    return b;
  }''')
    after('uint32_t      lpsRange  = probModel.getLPS(m_range);',
          '  geom::record(ctxId,probModel.state(),bin ^ unsigned(m_value >= ((m_range-lpsRange)<<7)),m_range,lpsRange);')
    out.mkdir(parents=True, exist_ok=True)
    patched=out/'Probe.cpp'
    patched.write_text(code,encoding='utf-8')
    db=json.loads((base/'compile_commands.json').read_text(encoding='utf-8'))
    cmd=shlex.split(next(e['command'] for e in db if e['file']==str(src)
                         and 'CMakeFiles/DecoderLib.dir/' in e['command']))
    obj=out/'Probe.o'
    compile_cmd = cmd[:cmd.index('-o')]+['-I'+str(HERE),'-c',str(patched),'-o',str(obj)]
    subprocess.run(compile_cmd, check=True)
    app=base/'source/App/DecoderApp'
    link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text(encoding='utf-8'))
    link[link.index('-o')+1]=str(out/'DecoderGeom')
    link.insert(1,str(obj))
    subprocess.run(link,cwd=app,check=True)
    print('reference',PIN,'adapter', hashlib.sha256((out/'DecoderGeom').read_bytes()).hexdigest())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base',type=Path,default=ROOT/'build/retrained-cabac-20261211-verified/current')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    build(args.base.resolve(),args.out.resolve())
