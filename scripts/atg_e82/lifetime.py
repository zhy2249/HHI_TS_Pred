"""Compile E8.2 runtime-controlled variants for lifetime and layout experiments."""
from pathlib import Path
import re,sys
base=Path(__file__).resolve().parent/'base'
def render(opt,out):
    z=(base/'Atg82.h').read_text()
    s=(base/'BinDecoder.cpp').read_text().replace('"CommonLib/Atg82.h"','"Atg82.h"')
    if 'T' in opt:
        # Scope metadata is meaningful at specific boundaries only. Elapsed
        # counts are unsigned differences, including wraparound.
        i=z.index('  const auto &m = p.a;')
        j=z.index('  if(c == 1223',i)
        z=z[:i]+'''  const auto &m = p.a;
  if ((m.node!=p.prevNode) | (m.tu!=p.prevTU) | (m.plane!=p.prevPlane))
  {
    p.occupied=p.visited=p.excess=p.miss=0;
    p.prevPlane=m.plane;
    if (m.node!=p.prevNode)
    {
      p.previous=p.activity;
      p.activity=0;
      p.ordinal=p.tick;
    }
    if (m.tu!=p.prevTU)
    {
      p.prevTU=m.tu;
      p.sinceGroup=p.tick;
    }
  }
'''+z[j:]
        z=z.replace('a.node==p.prevNode?p.ordinal:0','p.tick-p.ordinal')
        z=z.replace('a.tu!=p.prevTU || p.sinceGroup <','p.tick-p.sinceGroup <')
        z=z.replace('a.node!=p.prevNode?p.activity:p.previous','p.previous')
        z=z.replace('a.node==p.prevNode?p.activity:0','p.activity')
        i=z.index('  if (a.node != p.prevNode)')
        j=z.index('  if(g==12)',i)
        z=z[:i]+z[j:]
        z=z.replace('  p.prevTU=a.tu;\n  p.prevPlane=a.plane;\n','')
    if 'F' in opt:
        # Replace three prefix-dependent branches by integer selections.
        z=z.replace('''  if(g==12)
  {
    ++p.visited;
    p.occupied+=x;
    p.miss=x ? 0 : p.miss+1;
  }''','''  const unsigned sig = g == 12;
  p.visited += sig;
  p.occupied += sig & x;
  p.miss = (p.miss + sig) & ((sig & x) - 1u);''')
        i=z.index('  if (p.prevPhase != g+1)')
        j=z.index('  const auto &m = p.a;',i)
        z=z[:i]+'''  const bool sameGroup = p.prevPhase == g+1;
  p.run = sameGroup ? p.run : 0;
  p.external = sameGroup ? p.external : p.prevPhase;
  p.preceding = sameGroup ? p.preceding : p.lastRow;
  p.prevPhase = g+1;
'''+z[j:]
        z=z.replace('gr(p.external)','p.external')
    if 'B' in opt:
        s=s.replace('    const int shift = pick ? probModel.getRenormBitsLPS(lps) : int(upper < 256);\n    const unsigned mask = 0u-pick;', '''    const unsigned mask = 0u-pick;
    const unsigned mpsBits = upper < 256;
    const int shift = (probModel.getRenormBitsLPS(lps) & mask) | (mpsBits & ~mask);''')
    if 'H' in opt:
        # Isolate verbose observer code from the common path.
        s=s.replace('template<class BinProbModel> unsigned TBinDecoder<BinProbModel>::decodeBin(unsigned ctxId)','''#if JVET_BJUT_ATG_E82
#if defined(__GNUC__)
__attribute__((noinline,cold))
#endif
static void recordPathAudit(TsAudit::Native *a, unsigned c, unsigned x, unsigned price)
{
  a->bin(c,x,price);
}
#endif
template<class BinProbModel> unsigned TBinDecoder<BinProbModel>::decodeBin(unsigned ctxId)''')
        s=s.replace('tsAudit->bin(ctxId,y,probModel.estFracBits(y))','recordPathAudit(tsAudit,ctxId,y,probModel.estFracBits(y))')
    if 'P' in opt:
        # Compute selected delta operands exactly once, in a separate prefix.
        z=z.replace('inline unsigned row(State &p, unsigned c, unsigned q, unsigned g)','inline unsigned lookup(State &p, unsigned c, unsigned q, unsigned g)')
        z=z.replace('inline void push(State &p,unsigned c,unsigned q,unsigned x,unsigned g)','''inline unsigned row(State &p, unsigned c, unsigned q, unsigned g)
{
  const unsigned u=lookup(p,c,q,g);
  ++p.run;
  p.last[c]=++p.tick;
  p.prevShape=p.a.lw+p.a.lh;
  p.prevNode=p.a.node;
  p.lastRow=q;
  p.epN=p.epWord=0;
  return u;
}
inline void push(State &p,unsigned c,unsigned q,unsigned x,unsigned g)''')
        i=z.index('inline void push(')
        z=z[:i]+z[i:].replace('  ++p.run;\n  ++p.tick;\n  p.last[c]=p.tick;\n','').replace('  p.prevShape=a.lw+a.lh;\n  p.prevNode=a.node;\n  p.lastRow=q;\n  p.epN=p.epWord=0;\n','').replace('  const auto &a=p.a;\n','')
        assert 'T' in opt
    if 'V' in opt:
        # Use non-optimized probability update as a one-factor control.
        s=s.replace('probModel.updatePath(y);','probModel.update(y);')
    out.mkdir(exist_ok=True,parents=True)
    (out/'Atg82.h').write_text(z)
    (out/'BinDecoder.cpp').write_text(s)
if __name__=='__main__':
    for option in sys.argv[2:]:
        render(option,Path(sys.argv[1])/option)
