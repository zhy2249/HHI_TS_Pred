from pathlib import Path
here=Path(__file__).parent
import re
from gen import decode,generate,orig,branchgroup,rowbody
def special(z,opt):
    a=z.index('inline unsigned row(')
    pre=z[a:z.index('  const auto &a = p.a;',a)]
    before=z[:a]
    push=z[z.index('inline void push('):]
    trees=''
    inner=''
    for g in range(20):
        text=branchgroup(g,opt)
        if g in [12,13,10,16,6] or 'J' in opt:
            # Isolate the hot families so each computes only its live feature set.
            trees+='static unsigned family'+str(g)+'(State &p,unsigned c,unsigned q,unsigned g)\n{\n'
            trees+=rowbody(opt).replace('  const unsigned lx','  [[maybe_unused]] const unsigned lx')
            trees+='  const int extra = '+text+';\n  return AtgE4::odds[512*(48+std::clamp(d+extra,-48,48))+q];\n}\n'
            inner+=f'  case {g}: return family{g}(p,c,q,g);\n'
        else:
            inner+=f'  case {g}: {{\n'+rowbody(opt)+f'    const int extra = {text};\n    return AtgE4::odds[512*(48+std::clamp(d+extra,-48,48))+q];\n  }}\n'
    return before+trees+pre+'  switch(g)\n  {\n'+inner+'  default: return q;\n  }\n}\n'+push
def enhanced(opt,dst):
    z=generate(opt)
    if 'S' in opt:z=special(z,opt).replace('  const unsigned lx','  [[maybe_unused]] const unsigned lx')
    s=decode('0')
    s=s.replace('#include "CommonLib/AtgE4.h"','#include "CommonLib/AtgE4.h"\n#include "Atg82.h"')
    needle='  BinProbModel &probModel = m_ctx[ctxId];\n'
    fast=(here/'fast.inc').read_text()
    if 'B' in opt:
        a=fast.index('    const unsigned width =')
        b=fast.index('    m_bitsNeeded += shift;',a)
        fast=fast[:a]+'''    const int shift = pick ? probModel.getRenormBitsLPS(lps) : int(upper < 256);
    const unsigned mask = 0u-pick;
    m_range = (upper ^ ((upper ^ lps)&mask)) << shift;
    m_value = (m_value - (split&mask)) << shift;
'''+fast[b:]
    if 'H' in opt:
        fast=fast.replace('probModel.updatePath(y);','probModel.update(y);')
    assert s.count(needle)==1
    s=s.replace(needle,needle+fast)
    dst.mkdir(exist_ok=True,parents=True)
    (dst/'BinDecoder.cpp').write_text(s)
    (dst/'Atg82.h').write_text(z)
if __name__=='__main__':
    from link import build
    import sys
    r=Path(sys.argv[1]).resolve()
    for opt in sys.argv[2:]:
        dst=r/opt
        enhanced(opt,dst);build(r/'ref',dst)
        print(opt,flush=True)
