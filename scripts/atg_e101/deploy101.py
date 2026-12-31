from install101 import fields,common,T1
from cohort import *
anchor=R/'versions/A1/HHI'
def setup():
    def patch(f,b):
        p=W/f
        if p.read_text()!=b and sha(p)!=sha(anchor/f):raise ValueError(p)
        if p.read_text()!=b:write(p,b)
    mode=(anchor/T1/'Mode.h').read_text().replace('constexpr unsigned code(','inline unsigned code(').replace('constexpr unsigned fromCode(','inline unsigned fromCode(')
    patch(T1/'Mode.h',mode)
    patch(T1/'Model.h','''#pragma once
namespace e101 {
// One compiled model per distribution. Disabled builds still report their identity.
extern const char revision[];
extern const unsigned modelId;
}
''')
    st=(anchor/T1/'State.h').read_text()
    st=st.replace('struct State\n{','''struct Accumulator{
  int32_t base=0, scale=0, error=0, dot=0;
  uint8_t count=0;
};
static_assert((-1>>1)==-1, "Arithmetic right shift required");
struct State
{''')
    st=st.replace('  unsigned predict(const Point&);','''  Accumulator active[20]{};
  int feature=0;
  unsigned predict(const Point&);
  unsigned respond(unsigned group,unsigned raw,int score){
    const auto& h=active[group];
    feature=std::clamp(score,-24,24);
    // d and the published block estimates are in 1/64 units.
    int offset=(32*h.base+h.scale*feature+131072)>>18;
    return twoFine(raw,score+offset);
  }''').replace('#include "Mode.h"','#include "Mode.h"\n#include "Transfer.h"')
    st=st.replace('void advance(unsigned c,unsigned r,unsigned y) {','''void advance(unsigned c,unsigned r,unsigned row,unsigned y) {
    auto &h=active[families[c]];
    int e=1024*int(y)-int(2*row+1);
    h.error+=e;
    h.dot+=(feature*e)>>4;
    if(++h.count==8){
       h.base+=h.error-(h.base>>9);
       h.scale+=h.dot-(h.scale>>9);
       h.error=h.dot=0;h.count=0;
    }''')
    patch(T1/'State.h',st)
    flow=(anchor/T1/'Transfer.h').read_text().replace('} // namespace e101','''inline unsigned twoFine(unsigned r,int s){
  const int d=std::clamp(s,-96,96);
  return move(move(r,d,17),d,17);
}
} // namespace e101''')
    patch(T1/'Transfer.h',flow)
    for part in ['Encoder','Decoder']:
        file=f'source/Lib/{part}Lib/Bin{part}.cpp'
        patch(file,(anchor/file).read_text().replace('path.advance(ctxId,raw,bin);','path.advance(ctxId,raw,row,bin);'))
def emit(tag,sig,path,adaptive=True,mute=()):
    z,refs=fields()
    codes=[];costs=[]
    preamble='''#include "CommonDef.h"
#include "E101/Model.h"
namespace e101 {
const char revision[]="'''+tag+'''";
const unsigned modelId='''+hex(sig)+''';
}
#if JVET_BJUT_ATG_E101
#include "E101/State.h"
namespace e101 {
'''
    base=(anchor/common/'E101Engine.cpp').read_text()
    body=base[base.index('unsigned State::predict'):base.index('  case 0: {')]
    quot={159:('64*s','N+1'),166:('64*occ','mass+1'),172:('64*(x*x+y*y)','u*u+v*v+1')}
    def predicate(idx,v,bit):
        assert 0<=v<65535
        if idx in quot:
            upper=(v+1)*([65536,65536,2*65535*65535+1][[159,166,172].index(idx)])
            if idx==172:
                return f'((64*(x*x+y*y)<int64_t({v+1})*(int64_t(u)*u+int64_t(v)*v+1))<<{bit})'
            num,den=quot[idx]
            return f'(({num}<{v+1}u*unsigned({den}))<<{bit})'
        return f'((z[{idx}]<={v})<<{bit})'
    for g in range(20):
        lines=(path/f'{g}.code').read_text().splitlines()
        kind,n=map(int,lines[0].split())
        assert kind==3 and len(lines)==2*n+1
        at=[];used=set()
        for k in range(n):
            a=list(map(int,lines[2*k+1].split()));ws=list(map(int,lines[2*k+2].split()))
            assert len(ws)==64 and max(map(abs,ws))<=44 and len(a)==12
            if not any(ws):continue
            mask=[i for i in range(6)if any(ws[j]!=ws[j^(1<<i)]for j in range(64))]
            key=[(a[2*i],a[2*i+1],i)for i in mask]
            used|={c for c,v,j in key if c not in quot}
            expr=' | '.join(predicate(*t)for t in key) or '0'
            at.append(f'    d+=coeff[{len(codes)}][{expr}];\n');codes.append(ws)
        while True:
            prev=len(used)
            for k in list(used):used|=refs(z[k])
            if len(used)==prev:break
        assert not any(112<=q<128 or q in quot or q<0 or q>=240 for q in used)
        part='  case '+str(g)+': {\n'
        for i in sorted(used):part+=f'    const uint16_t z[{i}]=uint16_t({z[i]});\n'
        part+='    int d=0;\n'+''.join(at)
        part+='    return respond(g,a.r,d);\n'if adaptive and g not in mute else '    feature=0;return twoFine(a.r,d);\n'
        body+=re.sub(r'z\[(\d+)\]',r'q\1',part)+'  }\n'
        costs.append(dict(group=g,packets=len(at),upper_tests=6*len(at),used=len(used),source=n,bytes=88*len(at)))
    arr=',\n'.join('  {'+','.join(map(str,w))+'}'for w in codes)
    source=preamble+'alignas(64) static constexpr int8_t coeff[][64]={\n'+arr+'\n};\n'+body+'  }\n  return a.r;\n}\n} // namespace e101\n#endif\n'
    write(W/common/'E101Engine.cpp',source)
    dump(R/tag/'shape.csv',costs);sync()
    print(tag,len(codes),'worst-case table',88*len(codes)+1362,flush=True)
if __name__=='__main__':
    setup()
    spec=json.loads((R/'C/spec.json').read_text())
    i=spec['methods'].index('strong');assert spec['plan'][i]==['strong','peak',5]
    emit('C1',spec['ids'][i],R/'B/peak')

