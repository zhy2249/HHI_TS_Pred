"""Generate cost-matched hot-group variants for E8.1. All use the frozen predicates."""
from pathlib import Path
from enhance import enhanced,here
from gen import branchgroup,rowbody
import sys,re
def fast(opt,dst):
    enhanced(opt,dst)
    z=(dst/'Atg82.h').read_text()
    s=(dst/'BinDecoder.cpp').read_text()
    if 'G' in opt:
        # Dispatch popular groups ahead of the per-bin transition to fold dead stores and tests.
        a=z.index('inline unsigned row(')
        b=z.index('  switch(g)',a)
        begin=z[z.index('{',a)+1:b]
        z=z[:a]+'''inline void prepare(State &p,unsigned g)
{'''+begin[:begin.index('  if(c == 1223')]+'''}
inline unsigned row(State &p,unsigned c,unsigned q,unsigned g)
{
  if(c == 1223 && p.a.mask == 8) return 0;
'''+z[b:]
        z=z.replace('inline void push(', 'template<unsigned G> inline void push(')
        z=z.replace('unsigned x,unsigned g)\n{','unsigned x,unsigned group)\n{\n  const unsigned g = G < 20 ? G : group;')
        a=s.index('    const unsigned used = Atg82::')
        b=s.index('    return y;',a)+len('    return y;')
        block=s[a:b].replace('    const unsigned used = Atg82::row(path,ctxId,q,g);','').replace('Atg82::push(','Atg82::push<K>(')
        calls=[]
        for g in ([12,13,10,16,6] if 'F' in opt else [12,13]):
            calls.append('    if (g == '+str(g)+') return apply(std::integral_constant<unsigned,'+str(g)+'>{}, Atg82::family'+str(g)+'(path,ctxId,q,'+str(g)+'));')
        s=s[:a]+'''    Atg82::prepare(path,g);
    auto apply = [&](auto k, unsigned used) -> unsigned {
      constexpr unsigned K=decltype(k)::value;'''+block+'''
    };
'''+'\n'.join(calls)+'''
    return apply(std::integral_constant<unsigned,20>{}, Atg82::row(path,ctxId,q,g));'''+s[b:]
    if 'D' in opt:
        # Remove the zero sentinel and uint16 narrowing from legal geometry.
        def delta(m):
            x,y,t=m.group(1),m.group(2),int(m.group(3))
            if t==0:return f'({x} == 0 || {y} == 0)'
            return f'((!{x}) | (!{y}) | ({x}+8u <= {y}+{t}u))'
        z=re.sub(r'uint16_t\(delta\((a\.\w+|lx),(ly|lx)\)\) <= (\d+)',delta,z)
        z=z.replace('uint16_t(std::max(delta(a.lw0,lx),delta(a.ah0,ly))) <= 8','(a.lw0<=lx && a.ah0<=ly)')
        z=z.replace('uint16_t(std::min(delta(a.lw0,lx),delta(a.ah0,ly))) <= 8','(a.lw0<=lx || a.ah0<=ly)')
    if 'L' in opt:
        # Only differences belonging to the active scope are needed on ordinary visits.
        z=z.replace('  if ((m.node!=p.prevNode) | (m.tu!=p.prevTU) | (m.plane!=p.prevPlane))\n    p.occupied=p.visited=p.excess=p.miss=0;', '''  if ((m.node!=p.prevNode) | (m.tu!=p.prevTU) | (m.plane!=p.prevPlane))
  {
    p.occupied=p.visited=p.excess=p.miss=0;
    p.prevPlane=m.plane;
  }''').replace('  p.prevPlane=a.plane;\n','')
        z=z.replace('  p.prevShape=a.lw+a.lh;\n','').replace('    p.previous=p.activity;','    p.prevShape=a.lw+a.lh;\n    p.previous=p.activity;')
    if 'C' in opt:
        # Direction-free width selection, no branch to fetch the MPS renorm count.
        s=s.replace('const int shift = pick ? probModel.getRenormBitsLPS(lps) : int(upper < 256);','const int shift = pick ? probModel.getRenormBitsLPS(lps) : int(upper < 256);')
        s=s.replace('    m_value = (m_value - (split&mask)) << shift;', '    m_value = (m_value - (split&mask)) << shift;')
    (dst/'Atg82.h').write_text(z)
    (dst/'BinDecoder.cpp').write_text(s)
if __name__=='__main__':
    from link import build
    r=Path(sys.argv[1]).resolve()
    for opt in sys.argv[2:]:
        dst=r/opt
        fast(opt,dst);build(r/'ref',dst)
        print(opt,flush=True)
