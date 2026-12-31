from pathlib import Path
import sys,subprocess,shutil,concurrent.futures
from trees import code
from relink import link
from entropy import gen
def build(r,tag):
    out=r/tag
    if 'B' in tag:
        weights=[(a+b,b) for a,b in (map(int,s.split(',')) for s in (r/'micro/fit/paths.csv').read_text().splitlines())]
        code(out,tag,weights)
    else:gen(out,tag)
    p=out/'BinDecoder.cpp'
    s=p.read_text()
    shutil.copy2(Path(__file__).with_name('prob.h'),out/'prob.h')
    s=s.replace('#include "Atg83Direct.h"','#include "Atg83Direct.h"\n#include "prob.h"')
    if 'I' in tag:s=s.replace('const unsigned q = probModel.state_est();','const unsigned q = Atg84::estimate(probModel);')
    if 'U' in tag:s=s.replace('probModel.updatePath(y);','Atg84::update(probModel,y);')
    if 'R' in tag:s=s.replace('probModel.getRenormBitsLPS(lps) & mask','unsigned(__builtin_clz(lps|4)-23) & mask')
    if 'A' in tag:
        s=s.replace('const unsigned mask = 0u-pick;', 'const unsigned mask = 0u-pick;')
        i=s.index('    const unsigned mpsBits')
        j=s.index('    m_bitsNeeded += shift;',i)
        s=s[:i]+'''    const unsigned w = upper ^ ((upper ^ lps)&mask);
    const int shift = pick ? int(probModel.getRenormBitsLPS(lps)) : int(upper<256);
    m_range = w << shift;
    m_value = (m_value - (split&mask)) << shift;
'''+s[j:]
    p.write_text(s)
    link(out,Path('build/vscode-r'),[('BinDecoder.cpp','DecoderLib')])
if __name__=='__main__':
    r=Path(sys.argv[1])
    with concurrent.futures.ThreadPoolExecutor(4) as ex:list(ex.map(lambda c:build(r,c),sys.argv[2:]))
