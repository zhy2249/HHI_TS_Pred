"""Export one tagged interval predictor. Raw A0 and earlier predictors are absent from the package."""
from hub import *
C=W/'source/Lib/CommonLib';U=C/'E10'
A=R/'versions/A0/HHI/source/Lib/CommonLib'
def readmatrix(tag,m,g):
    name=f'{m}/{g}.bound';src=R/tag/name
    assert sha(src)==json.loads((R/tag/'weights.json').read_text())[name]
    seq=src.read_text().splitlines();k,d=map(int,seq[0].split())
    assert d==6 and k>=0 and len(seq)==1+k*65
    ss=[]
    for j in range(k):
        tests=list(map(int,seq[1+65*j].split()))
        assert len(tests)==12
        cut=list(zip(tests[::2],tests[1::2]))
        arcs=[tuple(map(int,line.split()))for line in seq[2+65*j:66+65*j]]
        assert len(arcs)==64 and all(0<=l<=h<=96 and -96<=t<=96 for t,l,h in arcs)
        ss.append((cut,arcs))
    return ss
def export(tag,default):
    spec=json.loads((R/tag/'fixed.json').read_text())
    profs=spec['profiles'];h=[int(x,0)for x in spec['markers']];sig=h[0]-1
    assert 1<=default<=len(profs) and h==list(range(sig+1,sig+len(h)+1))
    # Use the retrained, immutable starting headers and the multiplexed Current fallback.
    t=(A/'TypeDef.h').read_text()
    t=t[:t.index('// A0 diagnostic')]+'// '+tag+' profiles: '+', '.join(str(j+1)+'='+k for j,k in enumerate(profs))+'.\n'+t[t.index('#ifndef JVET_BJUT_ATG_E10'):]
    t=t.replace('ATG_E10 17','ATG_E10 '+str(default)).replace('ATG_E10 > 18','ATG_E10 > '+str(len(profs)))
    if not (C/'TypeDef.h').read_text()==t:write(C/'TypeDef.h',t)
    t=(A/'E10/Mode.h').read_text()
    t=t.replace('18u',f'{len(profs)}u').replace('0x6a00',hex(sig)).replace('"A0"','"'+tag+'"').replace('"HHI_ATG_E81",','"HHI_ATG_E81","HHI_ATG_E82","HHI_ATG_E84",')
    t=t[:t.index('inline constexpr unsigned sources')]+'inline bool uses(unsigned m,unsigned){return m!=0;}\n}\n'
    write(U/'Mode.h',t)
    large=U/'A0Tables.inc'
    if large.exists():
        assert sha(large)==sha(A/'E10/A0Tables.inc')
        large.replace(R/'A0/A0Tables.generated')
    # Identical predicate streams share the same evaluator.
    patterns={};tables=[];mapping=[];offs=[];entries=[]
    for m in profs:
        mapped=[];start=[]
        for g in range(20):
            ss=readmatrix(tag,m,g);key=tuple(tuple(cut)for cut,arcs in ss)
            if key not in patterns:patterns[key]=len(patterns)
            mapped.append(patterns[key]);start.append(len(tables))
            for cut,arcs in ss:tables.append(arcs)
            entries.append(dict(name=m,g=g,layers=len(ss),tests=6*len(ss),fields=len(set(c[0]for cut,arcs in ss for c in cut)),arc_bytes=192*len(ss),bound_terms=sum(l>0 or h<96 for cut,arcs in ss for d,l,h in arcs)))
        mapping.append(mapped);offs.append(start)
    dump(R/tag/'sizes.csv',entries)
    def grid(x):return '{\n'+',\n'.join('{'+','.join(map(str,z))+'}'for z in x)+'\n}'
    ar=grid([['{'+','.join(map(str,row))+'}'for row in b]for b in tables])
    s='''// '''+tag+''' frozen tables. An address chooses one transition, never a second predictor.
struct Rule {int8_t step;uint8_t low,high;};
static_assert(sizeof(Rule)==3);
alignas(64) constexpr Rule matrix[][64]='''+ar+''';
constexpr unsigned short starts[][20]='''+grid(offs)+''';
constexpr unsigned char policy[][20]='''+grid(mapping)+''';
inline int advance(int s,Rule t) {
  return std::clamp(s+int(t.step),int(t.low),int(t.high));
}
unsigned requestRow(unsigned m,unsigned g,const Input&x){
  const auto *b=matrix+starts[m-1][g];
  int s=48;
  switch(policy[m-1][g]){
'''
    for key,k in patterns.items():
        s+=f'  case {k}:\n'
        for index,cut in enumerate(key):
            expr=' | '.join('((x[%d]<=%d)<<%d)'%(f,v,j)for j,(f,v) in enumerate(cut))
            s+=f'    s=advance(s,b[{index}][{expr}]);\n'
        s+='    break;\n'
    s+='  }\n  return odds[512*s+x[1]];\n}\n'
    write(U/'Interval.inc',s)
    write(C/'E10Engine.cpp','''#include "CommonDef.h"
#if JVET_BJUT_ATG_E10
#include "E10/State.h"
namespace e10 {
namespace {
#include "E10/Rows.inc"
#include "E10/Interval.inc"
}
unsigned State::predict(const Point&pt) {
  Input z;
  materialise(z,pt,region,memory);
  return requestRow(mode,families[pt.c],z);
}
} // namespace e10
#endif
''')
    sync()
    print('export',tag,'preferred',profs[default-1],len(patterns),'layouts',len(tables),'words')
if __name__=='__main__':export(sys.argv[1],int(sys.argv[2]))
