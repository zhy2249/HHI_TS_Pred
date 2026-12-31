"""Materialize equivalent E8.3 variants in scratch only; do not update the model."""
from pathlib import Path
import json,subprocess,sys,shlex,shutil
t=Path(__file__).resolve().parent
src=t/'reference'
def generate(out,tag):
 out.mkdir(parents=True,exist_ok=True)
 s=(src/'BinDecoder.cpp').read_text()
 h=(src/'Atg83.h').read_text()
 g=(src/'Atg83Observe.h').read_text()
 if 'C' in tag:
    # Use the same bit test as TU::getCbfAtDepth. The first sample is also
    # a member of the contact, so a second call into residual() is unnecessary.
    for p in ['COMP_Y','COMP_Cb','COMP_Cr','id']:
        g=g.replace('TU::getCbf(tu,'+p+')','((tu.cbf['+p+'] >> tu.depth) & 1)')
    g=g.replace('    if (residual(*u))act+=size;', '''    const unsigned flags=residual(*u);
    if (!off) (edge ? e.above : e.left) = 1+flags;
    if (flags)act+=size;''')
    g=g.replace('e.left=1+residual(*l);','').replace('e.above=1+residual(*u);','')
    g=g.replace('  const int thick=edge?', '''  const unsigned shift=bits(len)-1;
  const auto scale=[&](unsigned x) {
    return (unsigned(len)&(unsigned(len)-1)) ? x/unsigned(len) : (x>>shift);
  };
  const int thick=edge?''')
    for x in ['8*size','intensity','weight','8*strong','8*skip','8*act','8*narrow']:
        g=g.replace(x+'/len','scale('+x+')')
    g=g.replace('  fill=1+std::min(16u,16*scale/bits(area));','''  // Bit lengths are in [1,32]. n <= area guarantees a ratio no greater than 16.
  static constexpr auto ratio=[]() {
    std::array<std::array<uint16_t,33>,33> z{};
    for(unsigned n=1;n<=32;++n) for(unsigned k=1;k<=n;++k) z[n][k]=1+16*k/n;
    return z;
  }();
  fill=ratio[bits(area)][scale];''')
    g=g.replace('#include "Atg83Evidence.h"','#include "Atg83Evidence.h"\n#include <array>')
 if 'P' in tag:
    # Use the caller's group. Only four groups receive updates. A zero shift
    # is the identity, including the two near-deterministic extreme rows.
    mask=sum(1<<i for i in (0,1,2,6,9,10,14))
    full=mask+sum(1<<i for i in (13,15,16))
    code='''
// Fast decoder keeps the pending update local to decodeBin. Never carry a
// pointer across a call or into the persistent state.
struct Pending
{
  Cell *cell=nullptr;
  unsigned q=0;
  inline unsigned pre(AtgPath::State &p,unsigned c,unsigned r,unsigned anchor,unsigned g)
  {
    const unsigned subset=p.mode==5 ? MASKFULL : MASKLIGHT;
    unsigned next=anchor;
    if((subset>>g)&1)
    {
      const int z=displacement(p,c,anchor,g);
      next=AtgE4::odds[512*(48+std::clamp(z,-48,48))+anchor];
    }
    constexpr unsigned slot[20]={0,4,4,4,4,4,4,4,4,4,1,4,3,2,4,4,4,4,4,4};
    const unsigned i=slot[g];
    if(i==4) return next;
    const unsigned j=(i==0 || i==3) ? unsigned(anchor>r)+2*unsigned(anchor<r) : 0;
    cell=&p.control.channel[i][j]; q=next;
    return AtgE4::odds[512*(48+cell->delta)+next];
  }
  void finish(unsigned y) const { if(cell) cell->add(q,y); }
};
'''.replace('MASKLIGHT',hex(mask)+'u').replace('MASKFULL',hex(full)+'u')
    h=h.replace('} // namespace Atg83',code+'} // namespace Atg83')
    s=s.replace('    if (path.mode >= 5) used = Atg83::project(path,ctxId,q,used);','    Atg83::Pending result83;\n    if (path.mode >= 5) used = result83.pre(path,ctxId,q,used,g);')
    s=s.replace('    if (path.mode >= 5) Atg83::observe(path,ctxId,q,y);','    result83.finish(y);')
 if 'K' in tag:
    assert 'P' in tag
    h=h.replace('    const unsigned subset=p.mode==5 ?', '    const unsigned subset=p.mode==5 ?')
    a=h.index('    const unsigned subset='); b=h.index('    constexpr unsigned slot',a)
    h=h[:a]+'''    unsigned next=anchor;
    if (g!=12 && !(g>=13 && (p.mode==6 && g!=14)))
    {
      const int z=displacement(p,c,anchor,g);
      if(z)next=AtgE4::odds[512*(48+std::clamp(z,-48,48))+anchor];
    }
'''+h[b:]
    h=h.replace('    return AtgE4::odds[512*(48+cell->delta)+next];','    return cell->delta ? AtgE4::odds[512*(48+cell->delta)+next] : next;')
 (out/'Atg83Observe.h').write_text(g)
 (out/'Atg83.h').write_text(h)
 (out/'BinDecoder.cpp').write_text(s)
def build(out,build_dir):
    src=Path.cwd()/'source/Lib/DecoderLib'
    db=json.loads((build_dir/'compile_commands.json').read_text())
    ld=build_dir/'source/App/DecoderApp'
    args=shlex.split((ld/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    lib=next((ld/p).resolve() for p in args if p.endswith('/libDecoderLib.a'))
    dest=out/lib.name
    shutil.copyfile(lib,dest)
    objects=[]
    for name in ('BinDecoder.cpp','CABACReader.cpp'):
        code=(out/name).read_text() if name=='BinDecoder.cpp' else (src/name).read_text()
        unit=out/name
        unit.write_text(code.replace('#include "CommonLib/Atg83','#include "Atg83'))
        row=next(z for z in db if z['file'].endswith('/'+name) and '/DecoderLib.dir/' in z['command'])
        cmd=shlex.split(row['command'])
        obj=out/(name+'.o')
        subprocess.run(cmd[:cmd.index('-o')]+['-I'+str(src),'-c',str(unit),'-o',str(obj)],check=True)
        objects.append(str(obj))
    subprocess.run(['ar','rcs',str(dest),*objects],check=True)
    args[args.index('-o')+1]=str(out/'DecoderApp')
    subprocess.run([str(dest) if p.endswith('/libDecoderLib.a') else p for p in args],cwd=ld,check=True)
if __name__=='__main__':
    dest=Path(sys.argv[1]).resolve();tag=sys.argv[2]
    generate(dest,tag)
    if len(sys.argv)>3:build(dest,Path(sys.argv[3]).resolve())
