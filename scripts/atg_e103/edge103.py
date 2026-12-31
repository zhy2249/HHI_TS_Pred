"""E1,E2 bounded contact and result-free auxiliary address templates."""
from piece103 import *
from direct103 import close,instant,carrier
from dag103 import atoms
def first():
    h=rename((frozen2/common/'E102/Node.h').read_text())
    start=h.index('inline void contact(')
    return h[:start]+'''// One legal contact on each edge. No edge walk or additional CU lookup.
inline void contact(Evidence &e,unsigned edge,const CodingUnit *u,const CodingStructure&,const Partitioner&part)
{
  if(!u)return;
  const auto ch=part.chType;
  const auto &rect=part.currArea().block(ch);
  const auto &k=u->block(ch);
  const int len=edge?rect.width:rect.height;
  const int extent=edge?k.width:k.height;
  const int from=edge?k.x-rect.x:k.y-rect.y;
  const int size=std::min(len,from+extent);
  if(size<=0)return;
  e.offset[edge]=1+unsigned(from<0)+2*unsigned(from+extent>len);
  e.cover[edge]=1+8*size/len;
  unsigned fill=0;
  (edge?e.bandA:e.bandL)=spanOf(*u,fill);
  (edge?e.fillA:e.fillL)=fill;
}
'''+h[h.index('inline void readNeighbours'):]
def compact(tag,m):
    if (R/tag/'decoded.csv').is_file():return
    phase='Near';route,sig,banks=getinput(phase,m)
    fields={k for b in banks for _,_,key,v in b for k,t in key}
    hidden=instant|{20,23,24,27,28,31,*range(309,315),329,330,331}
    assert not fields&(carrier|hidden)
    fresh={f'n.spectrum[{i}]'for i in range(4,14)}|{f'n.geo[{i}]'for i in [2,3,4,5,10,11,12,13,14,15]}
    for i,bank in enumerate(banks):
        assert not any(atoms(k,i)&fresh for _,_,key,v in bank for k,t in key)
    codeD(tag,phase,m)
    code=(W/common/'E103Engine.cpp').read_text()
    obs=rename((frozen2/common/'E102/Observation.h').read_text())
    put(dest/'Observation.h',obs.replace('auto v=m.getStateUsed(),u=m.getState();','auto u=m.getState();').replace('z.fast=v.first;z.slow=v.second;',''))
    h=close(code).replace('#include "link103.h"','#include "chord.h"').replace('return parallel(r,d);','return emit<2>(r,d);')
    h=h.replace('  uint64_t stack=0;\n','').replace('    stack=(stack<<6)|((g+1)*2+y);\n','')
    h=h.replace('time, last','time, last').replace('phase 15','phase 7').replace('Time, last identity and a marked row fit in a single write per syntax family.','Only the previous identifier and its clock are needed.')
    h=h.replace('  uint8_t pieces[2], half[2], offset[2], cover[2], thin[2], flags[2], support[2], narrow[2];','  uint8_t offset[2],cover[2];')
    h=h.replace('  uint8_t bandL, bandA, fillL, fillA, peaks[2], mean[2], strong[2], highest[2];','  uint8_t bandL,bandA,fillL,fillA;')
    h=h.replace('unsigned,unsigned y,uint32_t k','unsigned,unsigned,uint32_t k')
    h=h.replace('    memory.history=(memory.history<<16)|(2+2*c+y);','    memory.history=(memory.history<<16)|(2+2*c);')
    h=h.replace('    trail.see(c,r,y,memory.tick);','    trail.see(c,r,0,memory.tick);')
    if m=='n5':
        assert not any(k>=240 for k in fields)
        h=h[:h.index('// Zero code')]+h[h.index('struct State\n{'):]
        h=h.replace('  Trail trail{};\n','').replace('    trail.see(c,r,0,memory.tick);\n','')
    h=h.replace('sizeof(State)<=384','sizeof(State)<=256')
    put(dest/'State.h',h);put(dest/'Node.h',first())
    write(R/tag/'version.json',json.dumps(dict(tag=tag,phase=phase,model=m,route=route,sps=sig,design='E',strict=True),indent=1))
    build(tag)
if __name__=='__main__':
    for i in range(600):
        if (R/'D4/decoded.csv').exists() and (R/'Near/extra/means.csv').exists():break
        time.sleep(2)
    assert (R/'Near/extra/means.csv').exists()
    compact('E1','n0');compact('E2','n5')
