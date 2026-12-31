"""Keep the selected calibration cell and its prediction in the return value."""
import re,sys,concurrent.futures,shutil
from pathlib import Path
from inverse import invert
from relink import link
from exact import geometry
def create(r,t):
    out=invert(r,t)
    h=out/'Atg83Direct.h'
    b=out/'BinDecoder.cpp'
    s=h.read_text();a=b.read_text()
    s=s[:s.index('struct Pending')]+'''
inline void finish(State &p, unsigned ticket, unsigned y)
{
  if (ticket >= (1u<<18))
  {
    auto &cell=p.control.channel[(ticket>>18)&3][(ticket>>20)&3];
    cell.add((ticket>>9)&511,y);
  }
}
'''+s[s.index('static inline',s.index('struct Pending')):]
    def cal(m):
        k=m[1];slot=m[2]
        return '''  const unsigned j='''+slot+''';
  const auto &cell=p.control.channel['''+k+'''][j];
  const unsigned final=AtgE4::odds[512*(48+cell.delta)+row];
  return final | (row<<9) | ('''+k+'''u<<18) | (j<<20) | (1u<<22);'''
    s,n=re.subn(r'  pending.selected=&p.control.channel\[(\d)\]\[([^]]+)\];.*?  return [^;]+;',cal,s,flags=re.S)
    assert n==4
    s=s.replace(',Pending &pending','').replace(',pending)',')')
    a=a.replace('    Atg83Direct::Pending pending;\n    const unsigned used = path.mode>=5 ? Atg83Direct::row83(path,ctxId,q,g,pending) : Atg82::row(path,ctxId,q,g);','''    const unsigned ticket = path.mode>=5 ? Atg83Direct::row83(path,ctxId,q,g) : Atg82::row(path,ctxId,q,g);
    const unsigned used = ticket & 511;''')
    a=a.replace('pending.finish(y);','Atg83Direct::finish(path,ticket,y);')
    if 'G' in t:
        # Add 4 so that zero is not a used slot. Preserve a constant dispatch key.
        s=s.replace('if (ticket >= (1u<<18))','if (ticket>>18)')
        s=s.replace('p.control.channel[(ticket>>18)&3][(ticket>>20)&3]','p.control.channel[((ticket>>18)-1)/3][((ticket>>18)-1)%3]')
        s=re.sub(r'\| \((\d)u<<18\) \| \(j<<20\) \| \(1u<<22\)',r'| ((1+3*\1u+j)<<18)',s)
    if 'I' in t:
        shutil.copy2(Path(__file__).with_name('prob.h'),out/'prob.h')
        a=a.replace('#include "Atg83Direct.h"','#include "Atg83Direct.h"\n#include "prob.h"')
        a=a.replace('probModel.state_est();\n    const unsigned g','Atg84::estimate(probModel);\n    const unsigned g')
        a=a.replace('probModel.updatePath(y);','Atg84::update(probModel,y);')
    if 'a' in t:
        # Near leaves have exactly the same semantics without a clamp on z if |z|<=48.
        a=a.replace('    const unsigned lps = AtgE4::lps(m_range,used);','    const unsigned lps = 1 + ((m_range*((used ^ (0u-(used>>8)))&255))>>9);')
    h.write_text(s);b.write_text(a)
    units=[('BinDecoder.cpp','DecoderLib')]
    if 'O' in t:geometry(out);units.append(('CABACReader.cpp','DecoderLib'))
    link(out,Path('build/vscode-r'),units)
if __name__=='__main__':
    r=Path(sys.argv[1])
    with concurrent.futures.ThreadPoolExecutor(4)as ex:list(ex.map(lambda c:create(r,c),sys.argv[2:]))
