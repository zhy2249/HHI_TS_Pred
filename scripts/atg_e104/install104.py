"""Independent E10.4 code generation. All inputs are frozen and local."""
from native104 import *
from dag103 import decode as packed_rows
import re
frozen=R1/'versions/E2/HHI'
common=P('source/Lib/CommonLib');dest=common/'E104';original=frozen/common/'E101'
frozen2=R2/'versions/U1/HHI'
def put(path,value):
    path=W/path
    if not path.exists() or path.read_text()!=value:write(path,value)
e2=R3/'versions/E2/HHI'
def rename(s):
    return s.replace('E103','E104').replace('E10.3','E10.4').replace('e103','e104').replace('link103','link104')
def bootstrap():
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='codex/atg-e104'
    assert sha(e2/'E103-SHA256SUMS')==json.loads((e2.parent/'identity.json').read_text())['pack']
    changed=[]
    for line in (e2/'E103-SHA256SUMS').read_text().splitlines():
        h,s=line.split('  ',1)
        if s!='Makefile'and not s.startswith('source/'):continue
        if (W/s).is_file()and sha(W/s)==h:continue
        assert sha(e2/s)==h
        if s.endswith(('E103Engine.cpp','link103.h','moment.h')):continue
        x=rename((e2/s).read_text())
        if s.endswith('/Mode.h'):x=x.replace('"HHI_ATG_E102"}','"HHI_ATG_E102","HHI_ATG_E103"}')
        put(P(rename(s)),x);changed.append(s)
    assert (W/dest/'Node.h').exists()
    print('frozen syntax inputs verified',len(changed))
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

def replace_regions(s):
    raw=(original/'Observation.h').read_text()
    for typ,f in [('shape','size'),('geo','geo'),('fs','spectrum')]:
        data=re.search(typ+r'\[\d+\]=\{(.*?)\};',raw)[1].split(',')
        s=re.sub(r'n\.'+f+r'\[(\d+)\]',lambda m:data[int(m[1])].replace('a.','this->a.').replace('e.','evidence.'),s)
    return s

def optimize(body):
    for j in ['g',*range(20)]:
        u=f'trail.stamp[{j}]';v=f'p.tick+1-{u}'
        body=body.replace(f'{u}?bits({v}):0',f'bits(trail.age({j},p.tick))')
        body=body.replace(f'{u}?clip(int(std::min(65535u,{v}))):0',f'trail.age({j},p.tick)')
    assert 'stamp[' not in body
    body=re.sub(r'trail\.(code|saved)\[(\d+|g)\]',r'trail.\1(\2)',body)
    return replace_regions(body)
def getinput(phase,name):
    base=R/phase;spec=json.loads((base/'plan.json').read_text())
    _,route,sig=next(o for o in spec['modes']if o[0]==name)
    banks=[]
    for g in range(20):
        f=base/name/f'{g}.code'
        assert sha(f)==spec['hashes'][f'{name}/{g}.code']
        kind,n,w,b=map(int,f.read_text().splitlines()[0].split())
        rows0=list(packed_rows(f));assert len(rows0)==n and kind==4
        banks.append(rows0)
        for _,s,key,vec in rows0:
            for k,v in key:
                assert not 321<=k<=327
                if 240<=k<=259 or k==300:assert v<=7
                if k==332:assert v<=190
    return route,sig,banks
def intro(tag,sig):
    return f'''#include "CommonDef.h"
#include "E104/Model.h"
namespace e104 {{
const char revision[]="{tag}";
const unsigned modelId={hex(sig)};
}}
#if JVET_BJUT_ATG_E104
#include "E104/State.h"
namespace e104 {{
'''
def comparisons(i,k,t):
    if k==159:return f'((64*s<{t+1}u*unsigned(N+1))<<{i})'
    if k==166:return f'((64*occ<{t+1}u*unsigned(mass+1))<<{i})'
    if k==172:return f'((64*(x*x+y*y)<int64_t({t+1})*(int64_t(u)*u+int64_t(v)*v+1))<<{i})'
    return f'((z[{k}]<={t})<<{i})'
def declarations(used,z,refs):
    used=set(used)-{159,166,172}
    while True:
        old=len(used)
        for i in list(used):used|=refs(z[i])
        if old==len(used):break
    assert not any(112<=q<128 or q in (159,166,172)for q in used)
    return ''.join(f'    const uint16_t z[{i}]=uint16_t({z[i]});\n'for i in sorted(used))
def layer(head,group,act,slot,z,refs):
    if not act:return '  case '+str(group)+': slot=-1;return raw;\n'
    out='  case '+str(group)+': {\n'
    u=set();code=[];bias=0;addr=head
    for origin,step,key,vec in act:
        bias+=origin;used=[(i,k,h)for i,(k,h) in enumerate(key)if any(t!=vec[j^(1<<i)]for j,t in enumerate(vec))]
        u.update(k for i,k,h in used)
        x=' | '.join(comparisons(i,k,h)for i,k,h in used)or'0'
        code.append(f'    d+=term<{step}>({addr},{x});\n');addr+=12
    out+=declarations(u,z,refs)+f'    int d={bias};\n'+''.join(code)+f'    return project<{slot}>(a.r,d);\n  }}\n'
    out=re.sub(r'z\[(\d+)\]',r'q\1',out)
    def fold(m):
        v=m[1]
        if len(re.findall(r'\b'+v+r'\b',out))!=2 or not re.search(r'\b'+v+r'<=\d+',out):return m[0]
        return '    const int '+v+'=int('+m[2]+');'
    return re.sub(r'    const uint16_t (q\d+)=uint16_t\(clip\((.*)\)\);',fold,out)
def fast_lookup():
    return '''
// Three adjacent bytes hold eight signed-grid addresses. Three extra zero bytes
// permit a bounded unaligned word load on the last lane.
template<unsigned S> inline int term(unsigned offset,unsigned a){
  const unsigned i=offset+3u*(a>>3);
  uint32_t v;
#if defined(__BYTE_ORDER__) && (__BYTE_ORDER__ == __ORDER_LITTLE_ENDIAN__)
  std::memcpy(&v,cells+i,sizeof(v));
#else
  v=cells[i]+(uint32_t(cells[i+1])<<8)+(uint32_t(cells[i+2])<<16);
#endif
  return int(((v>>(3u*(a&7)))&7u)<<S);
}
'''
def codeD(tag,phase,name):
    route,sig,banks=getinput(phase,name);assert route==4
    inputs=R/phase/name/'rules'
    assert sha(inputs)==json.loads((R/phase/'plan.json').read_text())['rules'][name]
    volume=list(map(int,inputs.read_text().split()))
    if len(volume)==40:
        assert not any(volume[20:])
        volume=volume[:20]
    assert len(volume)==20
    z,refs=expanded()
    old=(frozen2/common/'E102Engine.cpp').read_text()
    entry=old[old.index('unsigned State::request'):old.index('  case 0: {')]
    entry=entry.replace('  const auto& p=','  [[maybe_unused]] const auto& p=')
    book=[];data=bytearray();body=''
    for i,sub in enumerate(['full','limited']):
        if i and volume==list(map(len,banks)):break
        body+=entry.replace('::request','::'+sub)
        addr=0
        for g,bank in enumerate(banks):
            intro0=addr;active=bank[:volume[g]]if i else bank
            assert volume[g]<=len(bank)
            slot=[5,10,11,12,13,17].index(g)if g in [5,10,11,12,13,17]else -1
            if i==0:
                for l,s,key,vec in bank:
                    assert len(key)==5 and len(vec)==32 and all(f<336 and t<4096 for f,t in key)
                    t=[(a-l)>>s for a in vec];assert all(0<=u<8 for u in t)
                    data+=sum(u<<(3*j)for j,u in enumerate(t)).to_bytes(12,'little')
                book.append(dict(group=g,packets=len(bank),early=volume[g],tests=5*len(bank),bias=sum(q[0]for q in bank),offset=addr,slot=slot))
            body+=layer(intro0,g,active,slot,z,refs)
            addr+=len(bank)*12
        assert addr==len(data)
        body+='  }\n  slot=-1;return raw;\n}\n'
    source='#include <cstring>\n'+intro(tag,sig)+'alignas(64) static constexpr uint8_t cells[]={\n'
    for k in range(0,len(data),24):source+='  '+','.join(str(x)for x in data[k:k+24])+',\n'
    source+='  0,0,0\n};\n'+fast_lookup()+optimize(body)
    small=sum((v==0)<<i for i,v in enumerate(volume))
    big=sum((not v)<<i for i,v in enumerate(banks))
    source+=f'''unsigned State::request(unsigned ctx,unsigned raw,const BinProbModel_Std& prob){{
  const bool light=a.qp<=94;
  const unsigned blocked=light?{small}u:{big}u;
  if(!a.qp || ((blocked>>families[ctx])&1u)){{slot=-1;return raw;}}
  return light?limited(ctx,raw,prob):full(ctx,raw,prob);
}}
}}
#endif
'''
    if volume==list(map(len,banks)):
        source=source.replace('return light?limited(ctx,raw,prob):full(ctx,raw,prob);','return full(ctx,raw,prob);')
    put(common/'E104Engine.cpp',source)
    fields={k for bank in banks for _,_,key,_ in bank for k,t in key}
    assert not any(i in fields for i in (1,34,100,101,104,106,107,108,109,110,111,196,198,199,204,206,207,228,229,304,305))
    assert not fields.intersection({16,19,33,196,197,200,201,230,234,235,301,304,305,308,328,333,*range(260,280),*range(315,321),20,23,24,27,28,31,*range(309,315),329,330,331})
    clock=any(k>=240 for k in fields)
    st=rename((R3/'versions'/('E1'if clock else 'E2')/'HHI'/common/'E103/State.h').read_text())
    if volume==list(map(len,banks)):
        st=re.sub(r'  unsigned limited[^;]+;\n','',st)
    put(dest/'State.h',st)
    write(R/tag/'version.json',json.dumps(dict(tag=tag,phase=phase,model=name,sps=sig,route=route,design='J',strict=True,clock=clock),indent=1));dump(R/tag/'shape.csv',book)
def build(tag):
    root=R/tag
    m=json.loads((root/'version.json').read_text())
    if (root/'decoded.csv').is_file():return
    if not (R/'versions'/tag/'identity.json').exists():
        path=R/('build'+tag+'.log');sync()
        with path.open('w')as f:subprocess.run(['make','-j'],cwd=W,stdout=f,stderr=f,check=True,env=dict(clean(),HHI_JOBS='5'))
        lock(tag,m['phase'],m['model'],True,False)
    validate(tag,False,3)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        if arg=='bootstrap':bootstrap();continue
        tag,phase,name=arg.split('/')
        codeD(tag,phase,name)
        if not os.getenv('PREPARE_ONLY'):build(tag)

