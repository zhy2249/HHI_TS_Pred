"""Private prototypes for faster E8.3-F decision evaluation. No syntax or encoding changes."""
from pathlib import Path
import sys,re,shutil,concurrent.futures
from relink import link
common=Path('source/Lib/CommonLib')
lib=Path('source/Lib/DecoderLib')
packed=r'''
// Each lane is < 7313 after addition. No carry can cross the four 16-bit lane boundaries.
inline constexpr auto packedOffsets=[]{
  std::array<uint64_t,1362> a{};
  for(unsigned c=0;c<a.size();++c)
    for(unsigned i=0;i<4;++i) a[c]|=uint64_t(AtgE4::offsets[4*c+i])<<(16*i);
  return a;
}();
inline int adjustmentAt(unsigned index, unsigned tag)
{
  const unsigned t=AtgE4::records[index];
  return (t>>8)==tag ? int((t & 255)^128)-128 : 0;
}
'''
def pack(s):
    return s.replace('const int e0 = AtgE4::adjustment(4*c, h), e1 = AtgE4::adjustment(4*c+1,p.token(1));\n  const int e2 = AtgE4::adjustment(4*c+2,p.token(2)), e3 = AtgE4::adjustment(4*c+3,p.token(3));','''const uint64_t ix = packedOffsets[c] + p.history;
  const int e0 = adjustmentAt(uint16_t(ix),4*c+1), e1 = adjustmentAt(uint16_t(ix>>16),4*c+2);
  const int e2 = adjustmentAt(uint16_t(ix>>32),4*c+3), e3 = adjustmentAt(unsigned(ix>>48),4*c+4);''')
def specialize(s,h,codes):
    i=h.index('inline unsigned decision(')
    prep=h[h.index('  // Normalize',i):h.index('  if(c == 1223',i)]
    mid=h[h.index('  ++p.run;',i):h.index('  return u;',i)]
    cases=''
    for g in [12,13,10,6,16]:
        if g not in codes:continue
        cases+=f'''  if constexpr (g=={g}) u=project{g}(p,c,q,family{g}(p,c,q,g),pending);\n'''
    h=h.replace('} // namespace Atg83Direct', '''template<unsigned g>
inline unsigned hot(State &p,unsigned c,unsigned q,Pending &pending)
{
'''+prep+'  unsigned u=0;\n'+cases+mid+'''  return u;
}
} // namespace Atg83Direct''')
    i=s.index('    Atg83Direct::Pending pending;')
    j=s.index('#else',i)
    tail=s[s.index('    const unsigned lps = AtgE4::lps',j):s.index('    return y;',j)+13]
    tail=tail.replace('#if JVET_BJUT_ATG_E83\n','').replace('#endif\n','')
    orig=s[i:j]
    part='''#if JVET_BJUT_ATG_E83
  // Selected only for regular F bins, with a known, constant family.
  auto fast=[&](auto group) -> unsigned {
    constexpr unsigned g=decltype(group)::value;
    const unsigned q = probModel.state_est();
    Atg83Direct::Pending pending;
    const unsigned used=Atg83Direct::hot<g>(path,ctxId,q,pending);
'''+tail+'''
  };
#endif
'''
    s=s.replace(orig,'''    if (path.mode==5)
    {
''' + ''.join(f'      if (g=={g}) return fast(std::integral_constant<unsigned,{g}>{{}});\n' for g in codes)+'''    }
'''+orig)
    s=s.replace('  if (usePath82)\n  {',part+'  if (usePath82)\n  {')
    return s,h
def gen(out,tag):
    out.mkdir(parents=True,exist_ok=True)
    s=(lib/'BinDecoder.cpp').read_text()
    b=(common/'Atg82.h').read_text()
    a=(common/'Atg83.h').read_text()
    h=(common/'Atg83Direct.h').read_text()
    if 'P' in tag:
        b=pack(b).replace('using AtgPath::State;',packed+'\nusing AtgPath::State;')
        h=pack(h)
    if 'T' in tag:
        h=h.replace('return d ? AtgE4::odds[512*(48+d)+row] : row;', 'return AtgE4::odds[512*(48+d)+row];')
        h=re.sub(r'uint16_t\(q>>3\) <= (\d+)',lambda m:'q < '+str((int(m[1])+1)*8)+'u',h)
        h=h.replace('z?AtgE4::odds[512*(48+std::clamp(z,-48,48))+q]:q;', 'AtgE4::odds[512*(48+std::clamp(z,-48,48))+q];')
    if 'S' in tag:s,h=specialize(s,h,[12,13,10] if 'X' not in tag else [12,13,10,6,16])
    for k,v in [('Atg82.h',b),('Atg83.h',a),('Atg83Direct.h',h)]:
        (out/k).write_text(v)
    s=s.replace('#include "CommonLib/Atg8','#include "Atg8')
    (out/'BinDecoder.cpp').write_text(s)
    return out
def main(tag):
    dest=gen(Path(sys.argv[1])/tag,tag)
    link(dest,Path('build/vscode-r'),[('BinDecoder.cpp','DecoderLib')])
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(4) as ex:list(ex.map(main,sys.argv[2:]))
