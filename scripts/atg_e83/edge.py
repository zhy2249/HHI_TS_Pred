"""Safe boundary specializations. Only replace full-coverage aggregate sums by the exact single-segment value."""
from pathlib import Path
import sys,re
from accelerate import build
from dispatch import fuse
def generate(out,tag):
    fuse(out,'CJ')
    p=out/'Atg83Observe.h';s=p.read_text()
    s=s.replace('  const auto ref=part.currArea().lumaPos();\n  const unsigned slice=cs.slice->m_independentSliceIdx,tile=cs.pps->getTileIdx(ref);\n','')
    s=s.replace('  const int len=edge?','  const int len=edge?')
    s=s.replace('  const Position origin=rect.pos();','''  const Position origin=rect.pos();
  const auto &first = u->block(ch);
  const int start = edge ? first.x-rect.x : first.y-rect.y;
  const int end = start + int(edge ? first.width : first.height);
  if (start <= 0 && end >= len)
  {
    // A constant field has the same average as its one input sample.
    unsigned fill;
    const unsigned band = spanOf(*u,fill);
    const unsigned flags = residual(*u);
    const unsigned perp = edge ? first.height : first.width;
    e.pieces[edge] = 1;
    e.offset[edge] = 1 + unsigned(start<0) + 2*unsigned(end>len);
    e.cover[edge] = 9;
    (edge ? e.above : e.left) = 1+flags;
    (edge ? e.bandA : e.bandL) = band;
    (edge ? e.fillA : e.fillL) = fill;
    e.highest[edge]=e.peaks[edge]=band;
    e.mean[edge]=fill;
    e.strong[edge]=band>=4 ? 8 : 0;
    e.thin[edge]=u->skip ? 9 : 1;
    e.support[edge]=flags ? 9 : 1;
    e.narrow[edge]=perp<unsigned(thick) ? 9 : 1;
    return;
  }
  const auto ref=part.currArea().lumaPos();
  const unsigned slice=cs.slice->m_independentSliceIdx,tile=cs.pps->getTileIdx(ref);''')
    p.write_text(s)
    if 'A' in tag:
        p=out/'Atg83.h';s=p.read_text()
        # Zero offset table is exactly the identity. Even zero delta can be folded in at a constant dependency cost.
        s=s.replace('return d ? AtgE4::odds[512*(48+d)+row] : row;','return AtgE4::odds[512*(48+d)+row];')
        s=s.replace('const unsigned row=z?AtgE4::odds[512*(48+std::clamp(z,-48,48))+q]:q;', 'const unsigned row=AtgE4::odds[512*(48+std::clamp(z,-48,48))+q];')
        p.write_text(s)
    if 'B' in tag:
        p=out/'Atg83.h';s=p.read_text()
        # Inline the first split and branchless terminal comparisons, keeping the two clipping steps.
        s=re.sub(r'uint16_t\(q>>3\) <= (\d+)',lambda m:'q < '+str((int(m[1])+1)*8)+'u',s)
        s=s.replace('return d ? AtgE4::odds[512*(48+d)+row] : row;','return AtgE4::odds[512*(48+d)+row];')
        s=s.replace('  pending.selected=&p.control.channel', '  pending.selected=&p.control.channel')
        p.write_text(s)
if __name__=='__main__':
    out=Path(sys.argv[1]).resolve()
    generate(out,sys.argv[2])
    if len(sys.argv)>3:build(out,Path(sys.argv[3]).resolve())
