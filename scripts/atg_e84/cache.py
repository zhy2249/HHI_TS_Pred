"""Prototype per-node common subexpression elimination on F-only predictors."""
from inverse import invert
from relink import link
from pathlib import Path
from exact import geometry
import sys,re,concurrent.futures
def make(r,t):
    out=invert(r,t)
    h=out/'Atg83Direct.h';s=h.read_text()
    c=out/'CABACReader.cpp'
    if 'O' in t:geometry(out)
    else:c.write_text(Path('source/Lib/DecoderLib/CABACReader.cpp').read_text())
    if 'Q' in t:
        old=c.read_text()
        stamp='      Atg83::open(path83.evidence,cuRestrictedLeft[ch],cuRestrictedAbove[ch],cs,partitioner);'
        assert old.count(stamp)==1
        parts=['    {',stamp,'      auto &e = path83.evidence;','      const auto &a = path83.a;',
               '      const unsigned lx = a.lw, ly = a.lh;',
               '      auto delta = [](unsigned x, unsigned y) { return x && y ? 8u + x - y : 0u; };']
        before=['std::max(delta(a.lw0,lx),delta(a.ah0,ly))','std::min(delta(a.lw0,lx),delta(a.ah0,ly))',
                'delta(a.lw0,lx)','delta(a.lh0,ly)','delta(a.aw0,lx)','delta(a.ah0,ly)',
                'a.lh0+a.aw0','int(a.left>=5)+int(a.above>=5)','lx+ly',
                'std::max(e.highest[0],e.highest[1])','std::max(e.mean[0],e.mean[1])','e.highest[0]+e.highest[1]-e.peaks[0]-e.peaks[1]',
                'std::max(e.fillL,e.fillA)','std::max(e.bandL,e.bandA)','e.mean[0]+e.mean[1]+a.lw+a.lh']
        slots=['top','px','py']
        for j,q in enumerate(before):
            dst=f'{slots[j//5]}[{j%5}]'
            assert 'e.'+dst not in s
            if j<9:
                s=s.replace(q,'p.evidence.'+dst)
            else:
                s=s.replace(q,'e.'+dst)
            parts.append(f'      e.{dst}=uint16_t({q});')
        parts.append('    }')
        c.write_text(old.replace(stamp,'\n'.join(parts)))
    if 'l' in t:
        # All tests of gr(external) are in significance. Cache the group instead.
        s=s.replace('p.external=p.token(0);','p.external=p.prevPhase;').replace('gr(p.external)','p.external')
        s=s.replace('  p.last[c]=++p.tick;','  ++p.tick;\n  if ((0xEA6FCu >> g)&1u) p.last[c]=p.tick;')
        groups={int(k) for k,z in re.findall(r'unsigned f(\d+)\((.*?)\n}',s,re.S)if 'p.last[c]' in z}
        assert 13 in groups
        s=s.replace('0xEA6FCu',hex(sum(1<<g for g in groups))+'u')
    h.write_text(s)
    link(out,Path('build/vscode-r'),[('BinDecoder.cpp','DecoderLib'),('CABACReader.cpp','DecoderLib')])
if __name__=='__main__':
    r=Path(sys.argv[1])
    with concurrent.futures.ThreadPoolExecutor(3) as ex:list(ex.map(lambda c:make(r,c),sys.argv[2:]))
