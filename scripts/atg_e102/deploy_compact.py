from common102 import *
import re
frozen=R1/'versions/E2/HHI'
common=P('source/Lib/CommonLib');dest=common/'E102';original=frozen/common/'E101'
def put(f,text):
    p=W/f
    if p.exists() and p.read_text()==text:return
    write(p,text)
def adapt(z):
    return z.replace('e101','e102').replace('E101','E102').replace('E10.1','E10.2')
def base():
    assert sha(frozen/'E101-SHA256SUMS')=='17b048d19587636c0d5a5d4a1d41f9bee2607015190aabd551f8cddf7a54f383'
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='codex/atg-e102'
    names=['Makefile','source/App/EncoderApp/encmain.cpp','source/Lib/CommonLib/ContextModelling.h','source/Lib/CommonLib/SequenceParameterSet.h','source/Lib/CommonLib/TypeDef.h']
    for a in ['Encoder','Decoder']:
        for f in ['Bin'+a+'.cpp','Bin'+a+'.h','CABAC'+('Writer' if a=='Encoder' else 'Reader')+'.cpp','VLC'+('Writer' if a=='Encoder' else 'Reader')+'.cpp']:
            names.append('source/Lib/'+a+'Lib/'+f)
    names+=['source/Lib/EncoderLib/'+v for v in ['CABACWriter.h','EncLib.cpp','EncSlice.cpp']]
    for name in names:
        z=adapt((frozen/name).read_text())
        if 'CABAC' in name:
            z=z.replace('    a.qp = cs.slice->m_iSliceQp + 64;', '''    // The pre-split control events form one observation segment. If it began
    // before the first CTU, its QP token stays zero until a split view begins.
    if(!p.memory.tick) p.qpReady=true;
    a.qp = p.qpReady ? cs.slice->m_iSliceQp + 64 : 0;''')
        z=z.replace('a.sm = unsigned(splitMode) + 1;','').replace('a.sm = unsigned(split) + 1;','')
        z='\n'.join(l.rstrip() if not l.strip() else l for l in z.split('\n'))
        put(name,z)
    for f in ['Family.h','Model.h','Mode.h']:
        s=adapt((original/f).read_text()).replace('"HHI_ATG_E10"}','"HHI_ATG_E10","HHI_ATG_E101"}')
        put(dest/f,s)
    p=adapt((original/'Node.h').read_text())
    p=p.replace('  a.node = ++p.node;\n','  p.qpReady=true;\n')
    p=p.replace('uint16_t &h, uint16_t &m','uint16_t &h')
    p=p[:p.index('    // Mirror')]+p[p.index('  };',p.index('    // Mirror')):]
    p=p.replace('a.lh0, a.left','a.lh0').replace('a.ah0, a.above','a.ah0').replace('e.lm=typeOf(*l);','').replace('e.am=typeOf(*u);','')
    put(dest/'Node.h',p)
    p=adapt((original/'Observation.h').read_text())
    p=p[:p.index('struct Region')]+p[p.index('template<class State,class Prob>'):]
    put(dest/'Observation.h',p)
    put(dest/'link102.h',(T/'basis102.h').read_text())
    put(dest/'moment.h',(T/'moment.h').read_text())
def fields():
    h=(original/'Evidence.h').read_text()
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

def expanded():
    z,refs=fields()
    for g in range(20):
        z[240+g]=f'trail.stamp[{g}]?bits(p.tick+1-trail.stamp[{g}]):0'
        z[260+g]=f'trail.saved[{g}]'
        z[280+g]=f'trail.code[{g}]'
    h=(T/'trail.h').read_text().split('  Gap read')[1]
    for i,exp in re.findall(r'z\[(\d+)\]=([^;]+);',h):
        if int(i)<60:continue
        exp=exp.replace('z[g]','(stamp[g]?bits(k+1-stamp[g]):0)')
        exp=re.sub(r'z\[(\d+)\]',lambda m:'z['+str(240+int(m[1]))+']',exp)
        exp=re.sub(r'\b(stamp|code|saved|stack|chain|prior|pulse)\b',r'trail.\1',exp)
        exp=re.sub(r'\bk\b','p.tick',exp)
        z[240+int(i)]=exp
    assert len(z)==336 and all(k in z for k in range(336))
    return z,refs

def state(tag,note,blind,dyn):
    u=adapt((original/'State.h').read_text())
    z=u[:u.index('struct Accumulator')].replace('#include "Transfer.h"','#include "moment.h"')
    z=z.replace('lm, am, prediction, tool,','prediction,').replace('  uint16_t r, rr, b, bb, diag, nst;\n','')
    z=z.replace('hx, hy, ax, ay, mx, my, rev, lastX, lastY;','hx, hy, mx, my, rev;')
    z=z.replace('  uint16_t dc, top[5], px[5], py[5], total, count, gt, tr;\n','')
    z=z.replace('site,node,tu,phase','phase').replace('ah0,left,above,sm,mode','ah0,sm,mode')
    z+='''// Each controller commits once at phase 15. Its publication excludes that outcome.
static_assert((-1 >> 1)==-1,"E10.2 needs an arithmetic signed shift");
'''
    if blind:
        z+='''struct Trail{
  uint32_t stamp[20]{};
  uint16_t code[20]{};
  uint16_t chain=0,prior=0;
  void see(unsigned c,unsigned,unsigned,uint32_t k){
    unsigned g=families[c];
    stamp[g]=k+1;code[g]=uint16_t(1+c);
    chain=prior==g+1?uint16_t(std::min(255,int(chain)+1)):1;
    prior=g+1;
  }
};
'''
    else:z+=u[u.index('struct Trail'):u.index('struct State\n{')]
    z+='''struct State
{
  Trail trail{};
  unsigned mode=0;
  bool qpReady=false;
  View a{};
  Evidence evidence{};
  uint16_t spectra[4]{};
  Memory memory{};
  void start() {const unsigned id=mode;*this=State{};mode=id;}
  void enterTU(unsigned depth) {
    a.clearCoeff(); a.td=uint16_t(depth);
    a.phase=6; a.mask=a.ypos=a.bpos=a.rpos=a.plane=0;
  }
  unsigned request(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);
'''
    if dyn:
        z+=f'''  Moment adjust[{len(dyn)}]{{}};
  int8_t slot=-1, feature=0;
  template<int I> inline unsigned project(int r,int d){{
    slot=I;
    if constexpr(I>=0){{
      feature=int8_t(std::clamp(d,-24,24));
      d=adjust[I].restore(d);
    }}
    return {note}(r,d);
  }}
'''
    else:z+=f'  template<int I> inline unsigned project(int r,int d){{return {note}(r,d);}}\n'
    z+='  void advance(unsigned c,unsigned r,unsigned row,unsigned y) {\n'
    if dyn:z+='    if(slot>=0)adjust[slot].observe(feature,row,y);\n'
    if blind:z+='    trail.see(c,r,0,memory.tick);\n    memory.history=(memory.history<<16)|(2+2*c);\n'
    else:z+='    trail.see(c,r,y,memory.tick);\n    memory.history=(memory.history<<16)|(2+2*c+y);\n'
    z+='''    memory.last=uint16_t(r);
    ++memory.tick;
  }
};
static_assert(sizeof(State)<=512,"State budget");
}
'''
    return z
def readrule(path):
    lines=path.read_text().splitlines()
    kind,n,w,b=map(int,lines[0].split())
    assert len(lines)==2*n+1
    rows=[]
    for i in range(n):
        u=list(map(int,lines[2*i+1].split()));vec=list(map(int,lines[2*i+2].split()))
        low,scale=u[0:2];axes=list(zip(u[2::2],u[3::2]))
        assert b in (4,8)and len(axes)==w and len(vec)==1<<w
        assert all(0<=c<336 and 0<=v<8192 for c,v in axes)
        if b==4:assert all(low<=val<=low+(15<<scale) and (val-low)%(1<<scale)==0 for val in vec)
        rows.append((low,scale,axes,vec))
    return kind,w,b,rows
def replace_regions(s):
    raw=(original/'Observation.h').read_text()
    for typ,f in [('shape','size'),('geo','geo'),('fs','spectrum')]:
        data=re.search(typ+r'\[\d+\]=\{(.*?)\};',raw)[1].split(',')
        s=re.sub(r'n\.'+f+r'\[(\d+)\]',lambda m:data[int(m[1])].replace('a.','this->a.').replace('e.','evidence.'),s)
    return s
def emit(tag,phase,name,blind):
    p=R/phase;spec=json.loads((p/'plan.json').read_text())
    entry=next(x for x in spec['modes']if x[0]==name);value,sig=entry[1:];gate=value>>3;route=value&7
    assert route in (0,1,2,3,4) and gate in (0,1,5,7)
    dyn={0:[],1:list(range(20)),2:[5,10,11,12,13,17],3:[10,12,13],4:[i for i in range(20)if i not in [12,13]]}[route]
    z,refs=expanded()
    codes=[];costs=[]
    preamble=f'''#include "CommonDef.h"
#include "E102/Model.h"
namespace e102 {{
const char revision[]="{tag}";
const unsigned modelId={hex(sig)};
}}
#if JVET_BJUT_ATG_E102
#include "E102/State.h"
namespace e102 {{
'''
    b=(frozen/common/'E101Engine.cpp').read_text()
    body=b[b.index('unsigned State::request'):b.index('  case 0: {')]
    body=re.sub('  if\\(prev.*\\n','',body).replace('  const auto& n=region;\n','')
    quot={159:('64*s','N+1'),166:('64*occ','mass+1'),172:('64*(x*x+y*y)','u*u+v*v+1')}
    def predicate(idx,v,bit):
        if idx in quot:
            if idx==172:return f'((64*(x*x+y*y)<int64_t({v+1})*(int64_t(u)*u+int64_t(v)*v+1))<<{bit})'
            num,den=quot[idx]
            return f'(({num}<{v+1}u*unsigned({den}))<<{bit})'
        return f'((z[{idx}]<={v})<<{bit})'
    basekind,w,bits,_=readrule(p/name/'0.code')
    note=['halves','one','quad','sharp','parallel'][basekind]
    for g in range(20):
        f=p/name/f'{g}.code'
        assert sha(f)==spec['hashes'][f'{name}/{g}.code']
        kind,width,nb,ls=readrule(f)
        assert (kind,width,nb)==(basekind,w,bits)
        if gate in (1,7) and g==12:ls=[]
        at=[];used=set();bias=0
        for low,scale,key,vec in ls:
            if not any(vec):continue
            if blind:
                assert all(j not in (16,20,24,28,19,23,27,31,33,196,197,200,201,230,234,235,301,304,305,328,333)and not 260<=j<280 and not 308<=j<=320 and not 329<=j<=331 for j,v in key)
            mask=[i for i in range(w)if any(vec[j]!=vec[j^(1<<i)]for j in range(1<<w))]
            used|={key[i][0]for i in mask if key[i][0]not in quot}
            addr=' | '.join(predicate(*key[i],i)for i in mask)or'0'
            if bits==4:
                bias+=low
                vals=[(v-low)>>scale for v in vec]
                packed=[vals[j]|vals[j+len(vals)//2]<<4 for j in range(len(vals)//2)]
                at.append(f'    d+=part<{scale}>({len(codes)},{addr});\n');codes.append(packed)
            else:
                at.append(f'    d+=coeff[{len(codes)}][{addr}];\n');codes.append(vec)
        while True:
            prev=len(used)
            for k in list(used):used|=refs(z[k])
            if len(used)==prev:break
        assert not any(112<=q<128 or q in quot or q<0 or q>=336 for q in used)
        part='  case '+str(g)+': {\n'
        for i in sorted(used):part+=f'    const uint16_t z[{i}]=uint16_t({z[i]});\n'
        part+=f'    int d={bias};\n'+''.join(at)
        sid=dyn.index(g) if g in dyn else -1
        if ls:part+=f'    return project<{sid}>(a.r,d);\n'
        else:part+='    return project<-1>(a.r,d);\n'
        body+=re.sub(r'z\[(\d+)\]',r'q\1',part)+'  }\n'
        costs.append(dict(group=g,packets=len(at),tests=w*len(at),used=len(used),bits=bits,width=w,slot=sid,bias=bias))
    body=replace_regions(body)
    arr=',\n'.join('  {'+','.join(map(str,w0))+'}'for w0 in codes)
    size=1<<(w-1) if bits==4 else 1<<w
    source=preamble+'alignas(64) static constexpr '+('u'if bits==4 else '')+'int8_t coeff[]['+str(size)+']={\n'+arr+'\n};\n'
    if bits==4:
        source+=f'''template<int s> inline int part(unsigned i,unsigned x){{
  unsigned v=coeff[i][x&{size-1}];
  return int(((v>>((x>>{w-1})*4))&15u)<<s);
}}
'''
    source+=body+'  }\n  return a.r;\n}\n} // namespace e102\n#endif\n'
    st=state(tag,note,blind,dyn)
    if gate:
        assert dyn
        # Same eligibility as the integer replay. It never needs a new per-bin state.
        pred={1:'g==12',5:'(g==12||g==13||g==16)&&span>=48',7:'g==12||(g==13&&span>=48)'}[gate]
        st=st.replace('  unsigned request(','''  unsigned run(unsigned ctx,unsigned raw,const BinProbModel_Std& prob){
    unsigned g=families[ctx];
    [[maybe_unused]] auto span=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
    if('''+pred+'''){slot=-1;return raw;}
    return request(ctx,raw,prob);
  }
  unsigned request(''')
    put(dest/'State.h',st)
    for side in ['Encoder','Decoder']:
        path=P('source/Lib')/(side+'Lib')/('Bin'+side+'.cpp')
        raw=(R/'versions/K0/HHI'/path).read_text()
        put(path,raw.replace('path.request(ctxId,raw,probModel)','path.run(ctxId,raw,probModel)')if gate else raw)
    put(common/'E102Engine.cpp',source)
    dump(R/tag/'shape.csv',costs)
    write(R/tag/'version.json',json.dumps(dict(tag=tag,phase=phase,model=name,blind=blind,route=route,gate=gate,sps=sig,kind=basekind),indent=1))
    print(tag,name,note,len(codes),'tables',size*len(codes),'bytes',len(dyn),'cells')
    sync()
if __name__=='__main__':
    if not (W/dest/'Mode.h').exists():base()
    emit(sys.argv[1],sys.argv[2],sys.argv[3],bool(int(sys.argv[4])))

