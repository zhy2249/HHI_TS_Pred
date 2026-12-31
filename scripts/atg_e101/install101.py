"""Non-temporal entropy experiment. Derive only shared entry hooks, all predictor code is local."""
from cohort import *
src=R10/'versions/U3/HHI'
common=P('source/Lib/CommonLib')
T0=common/'E10';T1=common/'E101'
def basefile(name):return (src/name).read_text()
def put(path,s):
    p=W/path
    if p.exists()and p.read_text()==s:return
    if p.exists()and not str(path).startswith('source/Lib/CommonLib/E101'):
        assert p.read_text()==subprocess.check_output(['git','show','813731b:'+str(path)],text=True,cwd=W),str(path)
    write(p,s.rstrip()+'\n')
def adapt(s):
    return s.replace('e10::','e101::').replace('namespace e10','namespace e101').replace('E10/','E101/').replace('m_e10Mode','m_e101Mode').replace('e10_identity','e101_identity').replace('e10profile','e101profile').replace('JVET_BJUT_ATG_E10','JVET_BJUT_ATG_E101').replace('HHI_ATG_E10','HHI_ATG_E101').replace('E10 ','E10.1 ')
def install():
    assert sha(src/'E10-SHA256SUMS')=='66ec260785bfcd7674e95f0d20cccbf0a45305b18713eae29173b666b455c2c0'
    put('Makefile',basefile('Makefile'))
    ctrl=basefile(common/'TypeDef.h')
    ctrl=ctrl[:ctrl.index('// E10.')]+'''// E10.1. Compile only the frozen non-temporal predictor in Model.h.
// 1 selects it by default. HHI_ATG_E101=0 restores the unmodified syntax at run time.
#ifndef JVET_BJUT_ATG_E101
#define JVET_BJUT_ATG_E101 1
#endif
#if (JVET_BJUT_ATG_E101 != 0 && JVET_BJUT_ATG_E101 != 1) || (JVET_BJUT_ATG_E101 && !CABAC_RETRAINED_INIT)
#error "E10.1 requires the retrained probability baseline and a binary switch"
#endif

'''+ctrl[ctrl.index('#ifndef __COMMONDEF__'):]
    put(common/'TypeDef.h',ctrl)
    names=['App/EncoderApp/encmain.cpp','Lib/CommonLib/ContextModelling.h','Lib/CommonLib/SequenceParameterSet.h']
    for a in ['Encoder','Decoder']:
        for f in ['Bin'+a+'.cpp','Bin'+a+'.h','CABAC'+('Writer' if a=='Encoder' else 'Reader')+'.cpp','VLC'+('Writer' if a=='Encoder' else 'Reader')+'.cpp']:
            names.append('Lib/'+a+'Lib/'+f)
    names+=['Lib/EncoderLib/'+v for v in ['CABACWriter.h','EncLib.cpp','EncSlice.cpp']]
    for name in names:
        f='source/'+name;s=basefile(f)
        s=re.sub(r'#if JVET_BJUT_ATG_E10\n[^\n]*(?:a\.col =|e10::capture\(cu\))[^\n]*\n#endif\n','',s)
        s=s.replace('e10::uses(m_binDecoder.path.mode,e10::K)','m_binDecoder.path.mode').replace('e10::uses(m_path->mode,e10::K)','m_path->mode').replace('e10::uses(coeff10->mode,e10::K)','coeff10->mode')
        s=adapt(s)
        assert not any(x in s for x in ('e101::capture','e101::uses','a.col =','E10/','ATG_E10\n')),name
        put(f,s)
    h=basefile(T0/'Node.h')
    h=h[:h.index('// One byte')] if '// One byte' in h else h[:h.index('inline uint8_t leafLabel')]
    h=h[:h.index('inline void readNeighbours')]+h[h.index('inline void readNeighbours'):].split('\n}')[0]+'\n}\n'
    h+=r'''
inline void enterNode(State& s,const CodingStructure&cs,Partitioner&part,
                      const bool (&canSpl)[6],const CodingUnit*left,const CodingUnit*above){
  splitView(s,cs,part,canSpl,left,above);
  readNeighbours(s.evidence,left,above,cs,part);
}
} // namespace e101
'''
    put(T1/'Node.h',adapt(h).replace('#include "CommonLib/Picture.h"\n',''))
    s=adapt(basefile(T0/'State.h')).replace('#include "Evidence.h"','#include "Observation.h"\n#include "Family.h"')
    s=s.replace('legal,col;','legal;').replace('  uint16_t texture9[144]{};\n','')
    s=s[:s.index('    if(mode==4)')]+'''    memory.last=uint16_t(r);
    memory.history=(memory.history<<16)|(2+2*c+y);
    ++memory.tick;
  }
};
static_assert(sizeof(State)<=1024);
} // namespace e101
'''
    s=s.replace('struct State\n{','''inline unsigned bits(unsigned x){return x?unsigned(32-__builtin_clz(x)):0u;}
inline uint16_t clip(int x){return uint16_t(std::clamp(x,0,65535));}
struct Memory{uint64_t history=0;uint16_t last=0;uint32_t tick=0;};
struct State
{''')
    put(T1/'State.h',s)
    put(T1/'Mode.h','''#pragma once
#include "CommonLib/CommonDef.h"
#include "Model.h"
#include <cstdlib>
#include <cstring>
namespace e101 {
constexpr unsigned limit=JVET_BJUT_ATG_E101;
constexpr unsigned code(unsigned m){return m==1 && limit ? modelId:0;}
constexpr unsigned fromCode(unsigned w){return w==modelId && limit ? 1u:0u;}
inline int encoderMode(){
  for(const char *k:{"HHI_ATG_E81","HHI_ATG_E82","HHI_ATG_E83","HHI_ATG_E84","HHI_ATG_E85","HHI_ATG_E9","HHI_ATG_E10"})
     if(std::getenv(k))return -1;
  const auto *x=std::getenv("HHI_ATG_E101");
  return !x?int(limit):!std::strcmp(x,"0")?0:limit&&!std::strcmp(x,"1")?1:-1;
}
}
''')
    sync()
def data(tag,m,g):
    base=R/tag;f=base/m/f'{g}.code';index=json.loads((base/'weights.json').read_text())
    assert index[str(f.relative_to(base))]==sha(f)
    lines=f.read_text().splitlines();kind,n=map(int,lines[0].split())
    assert len(lines)==2*n+1
    rows=[]
    for i in range(n):
        a=list(map(int,lines[2*i+1].split()));vals=list(map(int,lines[2*i+2].split()))
        assert len(a)==12 and len(vals)==64 and all(abs(v)<=32 for v in vals)
        rows.append((list(zip(a[::2],a[1::2])),vals))
    return kind,rows
def fields():
    h=(W/T1/'Evidence.h').read_text()
    z={int(k):v for k,v in re.findall(r'z\[(\d+)\]=([^;]+);',h)if not v.startswith('=')}
    for j in range(4):
        t=16+4*j
        z[t]=f'uint16_t(p.history>>{16*j})'
        z[t+1]=f'z[{t}]>>1'
        z[t+2]=f'z[{t}]?1+families[z[{t+1}]-1]:0'
        z[t+3]=f'z[{t}]?1+2*(z[{t+1}]==a.c+1)+(z[{t}]&1):0'
    z[33]='8*(z[16]&1)+4*(z[20]&1)+2*(z[24]&1)+(z[28]&1)'
    for i in range(12):z[40+i]=f'n.size[{i+2}]'
    for i in range(14):z[54+i]=f'n.geo[{i+2}]'
    for i in range(16):z[80+i]=f'n.spectrum[{i}]'
    for j,path in enumerate(['p.global','p.local[g]','p.pole[g]']):
        for i,exp in enumerate(['f','m/8','s/64']):
            z[112+3*j+i]='clip(8192+'+('((r>=256)?1:-1)*'if j==2 else '')+path+'.'+exp+')'
    assert len(z)==240 and all(x in z for x in range(240))
    def refs(t):return set(int(k)for k in re.findall(r'z\[(\d+)\]',t))
    return z,refs
def export(tag,m,identity):
    spec=json.loads((R/tag/'spec.json').read_text())
    sig=int(spec['tags'][spec['methods'].index(m)],0)
    write(W/T1/'Model.h',f'''#pragma once
namespace e101 {{
inline constexpr char revision[]="{identity}";
inline constexpr unsigned modelId={hex(sig)};
}}
''')
    z,refs=fields();tables=[];costs=[]
    code='''// Generated from independently fitted quantized groups. Addresses have no score feedback.
unsigned State::predict(const Point&a) {
  const unsigned g=families[a.c];
  const auto& n=region;
  const auto& p=memory;
  [[maybe_unused]] const int r=a.r, w=n.size[2],h=n.size[3],lw=n.size[10],lh=n.size[11],aw=n.size[12],ah=n.size[13];
  [[maybe_unused]] const int x=a.x,y=a.y,u=a.xEnd,v=a.yEnd,s=a.position,N=a.span,k=a.kind;
  [[maybe_unused]] const int mass=a.mass,occ=a.occupied;
  switch(g){
'''
    for g in range(20):
        kind,group=data(tag,m,g)
        assert kind in (0,1)
        used={i for key,_ in group for i,_ in key}
        n=len(used)
        while True:
            prior=len(used)
            for i in list(used):used|=refs(z[i])
            if len(used)==prior:break
        assert all(0<=j<240 and not 112<=j<128 and all(t<j for t in refs(z[j])) for j in used)
        sub=f'  case {g}: {{\n'
        for i in sorted(used):sub+=f'    const uint16_t z[{i}]=uint16_t({z[i]});\n'
        if group:
            sub+='    int d=0;\n'
            for key,v in group:
                b=' | '.join(f'((z[{j}]<={q})<<{bit})'for bit,(j,q)in enumerate(key))
                sub+=f'    d+=coeff[{len(tables)}][{b}];\n'
                tables.append(v)
            sub+='    return '+['flow','two'][kind]+'(a.r,d);\n'
        else:sub+='    return a.r;\n'
        code+=re.sub(r'z\[(\d+)\]',r'q\1',sub)+'  }\n'
        costs.append(dict(group=g,mode=kind,addresses=len(group),fields=n,closure=len(used),storage=88*len(group)))
    code+='  }\n  return a.r;\n}\n'
    table=',\n'.join('  {'+','.join(map(str,w))+'}'for w in tables)
    write(W/common/'E101Engine.cpp','''#include "CommonDef.h"
#if JVET_BJUT_ATG_E101
#include "E101/State.h"
#include "E101/Transfer.h"
namespace e101 {
alignas(64) static constexpr int8_t coeff[][64]={
'''+table+'\n};\n'+code+'} // namespace e101\n#endif\n')
    dump(R/tag/(m+'_shape.csv'),costs);print(identity,m,len(tables),'packets',88*len(tables)+1362,'bytes incl family')
    sync()
if __name__=='__main__':
    if sys.argv[1]=='init':install()
    export(*sys.argv[2:])
