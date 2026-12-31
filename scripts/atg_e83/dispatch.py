"""Specialize each stage on the family that is already known. No extra model."""
from pathlib import Path
import sys,re,json,shlex,shutil,subprocess
from accelerate import generate,build,src
common=Path(__file__).resolve().parents[2]/'source/Lib/CommonLib'
def fuse(folder,tag):
    generate(folder,tag)
    old=(common/'Atg82.h').read_text()
    h=(folder/'Atg83.h').read_text()
    s=(folder/'BinDecoder.cpp').read_text()
    header='''
namespace Atg83Direct
{
using namespace Atg82;
using Atg83::bits;
struct Pending
{
  Atg83::Cell *selected = nullptr;
  unsigned uncalibrated = 0;
  void finish(unsigned bit) const
  {
    if (selected) selected->add(uncalibrated,bit);
  }
};
'''
    # The three trees for the optional extended channels can be bypassed for L.
    for k in range(20):
        hits=re.search(rf'^  case {k}:\n(.*?)(?=^  (?:case |default:))',h,re.M|re.S)
        if hits:
            header+=f'''static inline int delta83_{k}(const State &p,unsigned c,unsigned q)
{{
  [[maybe_unused]] const auto &a=p.a;
  [[maybe_unused]] const auto &e=p.evidence;
'''+hits[1]+'}\n'
        if hits or k==12:
            header+=f'''static inline unsigned project{k}(State &p,unsigned c,unsigned raw,unsigned q,Pending &pending)
{{
'''
            if hits:
                header+=f'  const int z=delta83_{k}(p,c,q);\n  const unsigned row=z?AtgE4::odds[512*(48+std::clamp(z,-48,48))+q]:q;\n'
            else:header+='  const unsigned row=q;\n'
            if k in (0,10,12,13):
                slot={0:0,10:1,13:2,12:3}[k]
                key='unsigned(q>raw)+2*unsigned(q<raw)' if k in (0,12) else '0'
                header+=f'''  pending.selected=&p.control.channel[{slot}][{key}];
  pending.uncalibrated=row;
  const int d=pending.selected->delta;
  return d ? AtgE4::odds[512*(48+d)+row] : row;
}}
'''
            else:header+='  return row;\n}\n'
    f=old[old.index('inline unsigned lookup('):old.index('inline void push(')]
    f=f.replace('inline unsigned lookup(State &p, unsigned c, unsigned q, unsigned g)','inline unsigned decision(State &p, unsigned c, unsigned q, unsigned g,Pending &pending)')
    f=f.replace('inline unsigned row(State &p, unsigned c, unsigned q, unsigned g)','inline unsigned row83(State &p, unsigned c, unsigned q, unsigned g,Pending &pending)')
    f=f.replace('const unsigned u=lookup(p,c,q,g);','const unsigned u=decision(p,c,q,g,pending);')
    f=f.replace('if(c == 1223 && p.a.mask == 8) return 0;','if(c == 1223 && p.a.mask == 8) return project14(p,c,q,0,pending);')
    def adjust(m):
        k=int(m[1]);body=m[2]
        if k not in [0,1,2,6,9,10,12,13,14,15,16]:return m[0]
        return f'  case {k}:'+re.sub(r'return (AtgE4::odds[^;]+|family\d+\(p,c,q,g\));',rf'return project{k}(p,c,q,\1,pending);',body)
    f,n=re.subn(r'^  case (\d+):(.*?)(?=^  (?:case |default:))',adjust,f,flags=re.M|re.S)
    assert n==20 and f.count('return project')==12
    h+='\n'+header+f+'} // namespace Atg83Direct\n'
    s=s.replace('''    unsigned used = Atg82::row(path,ctxId,q,g);
#if JVET_BJUT_ATG_E83
    if (path.mode >= 5) used = Atg83::project(path,ctxId,q,used);
#endif''','''#if JVET_BJUT_ATG_E83
    Atg83Direct::Pending pending;
    const unsigned used = path.mode>=5 ? Atg83Direct::row83(path,ctxId,q,g,pending) : Atg82::row(path,ctxId,q,g);
#else
    const unsigned used = Atg82::row(path,ctxId,q,g);
#endif''')
    s=s.replace('    if (path.mode >= 5) Atg83::observe(path,ctxId,q,y);','    pending.finish(y);')
    assert 'pending.finish' in s
    (folder/'Atg83.h').write_text(h)
    (folder/'BinDecoder.cpp').write_text(s)
if __name__=='__main__':
    out=Path(sys.argv[1]).resolve()
    fuse(out,sys.argv[2])
    if len(sys.argv)>3:build(out,Path(sys.argv[3]).resolve())
