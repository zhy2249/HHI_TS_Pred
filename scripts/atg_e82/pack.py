"""Equivalent representation for four lag addresses and persistent geometry."""
from pathlib import Path
from hot import fast,here
from gen import common
import re,sys
def packed(opt,dst):
    fast(opt,dst)
    z=(dst/'Atg82.h').read_text()
    s=(dst/'BinDecoder.cpp').read_text()
    if 'W' in opt:
        helper='''
// All four offsets are adjacent. History contains four unsigned 16-bit tokens.
// The largest possible sum is smaller than the record count, so no lane can carry.
inline uint64_t indices(unsigned c, uint64_t h)
{
  static_assert(sizeof(AtgE4::records)/sizeof(uint32_t) < 65536,"address lanes");
  uint64_t o;
#if defined(__BYTE_ORDER__) && (__BYTE_ORDER__ == __ORDER_LITTLE_ENDIAN__)
  std::memcpy(&o,AtgE4::offsets+4*c,sizeof(o));
#else
  o=0;
  for (unsigned i=0;i<4;++i) o |= uint64_t(AtgE4::offsets[4*c+i])<<(16*i);
#endif
  return h+o;
}
inline int edge(unsigned key, uint16_t index)
{
  const unsigned entry=AtgE4::records[index];
  return entry>>8 == key+1 ? int((entry & 255u)^128u)-128 : 0;
}
'''
        z=z.replace('using AtgPath::State;', 'using AtgPath::State;\n'+helper).replace('#include <array>','#include <array>\n#include <cstring>')
        z=z.replace('  const int e0 = AtgE4::adjustment(4*c, h), e1 = AtgE4::adjustment(4*c+1,p.token(1));\n  const int e2 = AtgE4::adjustment(4*c+2,p.token(2)), e3 = AtgE4::adjustment(4*c+3,p.token(3));','''  const uint64_t ix = indices(c,p.history);
  const int e0 = edge(4*c,uint16_t(ix)), e1 = edge(4*c+1,uint16_t(ix>>16));
  const int e2 = edge(4*c+2,uint16_t(ix>>32)), e3 = edge(4*c+3,uint16_t(ix>>48));''')
    if 'A' in opt:
        a=z.index('  if (p.prevPhase != g+1)')
        b=z.index('  const auto &m = p.a;',a)
        z=z[:a]+'''  const bool sameFamily = p.prevPhase == g+1;
  p.run = sameFamily ? p.run : 0;
  p.external = sameFamily ? p.external : p.prevPhase;
  p.preceding = sameFamily ? p.preceding : p.lastRow;
  p.prevPhase = g+1;
'''+z[b:]
        z=z.replace('gr(p.external)','p.external')
    if 'Y' in opt:
        a=z.index('  const auto &m = p.a;')
        b=z.index('    p.occupied=p.visited=p.excess=p.miss=0;',a)+len('    p.occupied=p.visited=p.excess=p.miss=0;')
        z=z[:a]+'''  const auto &m = p.a;
  if ((m.node!=p.prevNode) | (m.tu!=p.prevTU) | (m.plane!=p.prevPlane))
  {
    p.occupied=p.visited=p.excess=p.miss=0;
    p.prevPlane=m.plane;
    if (m.node!=p.prevNode)
    {
      // Unused E8.1 storage, now holds four node-constant unsigned geometry differences.
      p.prevMask=delta(m.lh0,m.lh) + 256u*delta(m.aw0,m.lw)
                 + 65536u*delta(m.lw0,m.lw) + 16777216u*delta(m.ah0,m.lh);
    }
  }'''+z[b:]
        z=z.replace('  p.prevPlane=a.plane;\n','')
        for j,k in enumerate(['a.lh0,ly','a.aw0,lx','a.lw0,lx','a.ah0,ly']):
            z=z.replace('delta('+k+')',f'((p.prevMask>>{8*j})&255u)')
    if 'I' in opt:
        # Invert each comparison of the projected E4 row, using the exact shared integer table.
        src=(common/'AtgE4Table.inc').read_text().split('odds[49664] = {')[1]
        lut=list(map(int,re.findall(r'[0-9]+',src)))
        assert len(lut)==49664
        cuts=sorted(set(int(x) for x in re.findall(r'AtgE4::odds\[\(48\+d\)\*512\+q\] < (\d+)u',z)))
        tables=''
        import bisect
        for k in cuts:
            a=[bisect.bisect_left(lut[512*i:512*(i+1)],k) for i in range(97)]
            tables+='inline constexpr uint16_t cut'+str(k)+'[97] = {'+','.join(map(str,a))+'};\n'
            z=z.replace(f'AtgE4::odds[(48+d)*512+q] < {k}u',f'q < cut{k}[48+d]')
        z=z.replace('using AtgPath::State;', 'using AtgPath::State;\n'+tables)
    (dst/'Atg82.h').write_text(z)
    (dst/'BinDecoder.cpp').write_text(s)
if __name__=='__main__':
    from link import build
    r=Path(sys.argv[1]).resolve()
    for opt in sys.argv[2:]:
        dst=r/opt
        packed(opt,dst);build(r/'ref',dst)
        print(opt,flush=True)
