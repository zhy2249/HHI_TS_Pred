"""Compile the bounded spatial estimator. No other decoder changes."""
from install104 import *
from dag103 import atoms
def prepare(tag,phase,name):
    assert json.loads((R/phase/'plan.json').read_text())['extra']['taps']==sha(T/'taps.inc')
    codeD(tag,phase,name)
    _,_,banks=getinput(phase,name)
    for g,bank in enumerate(banks[:3]):
        for l,s,key,w in bank:
            for f,t in key:assert not any(x.startswith(('trail.','p.','prev['))for x in atoms(f,g))
    state=(W/dest/'State.h').read_text()
    state=state.replace('  uint8_t offset[2],cover[2];','  uint8_t pieces[2],half[2],offset[2],cover[2],thin[2],flags[2],support[2],narrow[2];')
    state=state.replace('  uint8_t bandL,bandA,fillL,fillA;','  uint8_t bandL,bandA,fillL,fillA,peaks[2],mean[2],strong[2],highest[2];')
    put(dest/'State.h',state)
    old=rename((e2/common/'E103/Node.h').read_text())
    h=old[:old.index('// One legal contact')]+(T/'taps.inc').read_text()+'\n'+old[old.index('inline void readNeighbours'):]
    put(dest/'Node.h',h.replace('contact(e,','taps(e,'))
    v=R/tag/'version.json';meta=json.loads(v.read_text());meta['design']='K'
    write(v,json.dumps(meta,indent=1))
def start(args):
    for _ in range(600):
        if (R/'Taps/extra/means.csv').exists():break
        time.sleep(3)
    assert (R/'Taps/extra/means.csv').exists()
    for arg in args:
        tag,phase,name=arg.split('/')
        if (R/tag/'decoded.csv').is_file():continue
        prepare(tag,phase,name)
        build(tag)
if __name__=='__main__':start(sys.argv[1:])
