from pathlib import Path
import sys,re,shutil,subprocess,concurrent.futures
from trees import code
from relink import link
from entropy import gen
from units import build as build0
def geometry(out):
    t=Path('scripts/atg_e83')
    sys.path.append(str(t.resolve()))
    from edge import generate
    tmp=out/'geometry'
    generate(tmp,'E')
    g=(tmp/'Atg83Observe.h').read_text()
    # Direct computation of the checkerboard parity on powers of two.
    for a,n in [('x','width'),('y','height')]:
        g=g.replace(f'unsigned(x.{a}/x.{n})&3',f'(unsigned(x.{a})>>(bits(x.{n})-1))&3')
    g=g.replace('  e.dep=cs.slice->m_depQuantEnabledIdc;\n  e.type=unsigned(cs.slice->m_uiTLayer)+1;', '')
    (out/'Atg83Observe.h').write_text(g)
    src=Path('source/Lib/DecoderLib/CABACReader.cpp').read_text().replace('"CommonLib/Atg83Observe.h"','"Atg83Observe.h"')
    (out/'CABACReader.cpp').write_text(src)
def create(r,tag):
    out=r/tag
    weights=[(a+b,b) for a,b in (map(int,s.split(',')) for s in (r/'micro/fit/paths.csv').read_text().splitlines())]
    code(out,tag,weights)
    p=out/'BinDecoder.cpp'
    s=p.read_text()
    shutil.copy2(Path(__file__).with_name('prob.h'),out/'prob.h')
    s=s.replace('#include "Atg83Direct.h"','#include "Atg83Direct.h"\n#include "prob.h"')
    if 'I' in tag:s=s.replace('const unsigned q = probModel.state_est();','const unsigned q = Atg84::estimate(probModel);')
    if 'U' in tag:s=s.replace('probModel.updatePath(y);','Atg84::update(probModel,y);')
    if 'R' in tag:s=s.replace('probModel.getRenormBitsLPS(lps) & mask','unsigned(__builtin_clz(lps|4)-23) & mask')
    if 'X' in tag:
        s=s.replace('#include "Atg83.h"','#pragma GCC target("avx2,bmi,bmi2,lzcnt")\n#include "Atg83.h"')
    if 'Y' in tag:
        for f in ['Atg82.h','Atg83Direct.h']:
            u=out/f;v=u.read_text()
            v=v.replace('return x && y ? 8u + x - y : 0u;', 'return (8u+x-y)&(0u-((x!=0u)&(y!=0u)));')
            v=re.sub(r'uint16_t\(delta\(([^,]+),([^)]+)\)\) <= (\d+)',lambda m:f'((!{m[1]})|(!{m[2]})|(uint16_t(8u+{m[1]}-{m[2]})<={m[3]}))',v)
            v=v.replace('uint16_t(bucket(std::min(a.bpos,a.rpos))) <= 1','std::min(a.bpos,a.rpos) <= 1')
            u.write_text(v)
    p.write_text(s)
    names=[('BinDecoder.cpp','DecoderLib')]
    if 'O' in tag:
        geometry(out);names.append(('CABACReader.cpp','DecoderLib'))
    link(out,Path('build/vscode-r'),names)
if __name__=='__main__':
    r=Path(sys.argv[1])
    with concurrent.futures.ThreadPoolExecutor(4) as ex:list(ex.map(lambda c:create(r,c),sys.argv[2:]))
