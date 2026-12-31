"""Independent E10.3 code generation. All inputs are frozen and local."""
from native103 import *
from dag103 import decode as packed_rows
import re
frozen=R1/'versions/E2/HHI'
common=P('source/Lib/CommonLib');dest=common/'E103';original=frozen/common/'E101'
frozen2=R2/'versions/U1/HHI'
def put(path,value):
    path=W/path
    if not path.exists() or path.read_text()!=value:write(path,value)
def rename(s):
    return s.replace('E102','E103').replace('E10.2','E10.3').replace('e102','e103').replace('link102','link103')
def bootstrap():
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='codex/atg-e103'
    assert sha(frozen2/'E102-SHA256SUMS')==json.loads((frozen2.parent/'identity.json').read_text())['pack']
    changed=[]
    for line in (frozen2/'E102-SHA256SUMS').read_text().splitlines():
        h,s=line.split('  ',1)
        if s!='Makefile'and not s.startswith('source/'):continue
        if s.startswith('source/Lib/CommonLib/E102Engine')or s.endswith('/E102/State.h'):continue
        if (W/s).is_file()and sha(W/s)==h:continue
        assert sha(frozen2/s)==h
        x=rename((frozen2/s).read_text())
        if s.endswith('/Mode.h'):x=x.replace('"HHI_ATG_E101"}','"HHI_ATG_E101","HHI_ATG_E102"}')
        put(P(rename(s)),x);changed.append(s)
    assert (W/dest/'Node.h').exists()
    print('frozen syntax inputs verified',len(changed))
def state():
    old=rename((frozen2/common/'E102/State.h').read_text())
    s=old[:old.index('struct Trail{')]+'''// Time, last identity and a marked row fit in a single write per syntax family.
struct Trail {
  uint32_t item[20]{};
  uint8_t chain=0,prior=0;
  uint32_t pulse=0;
  uint64_t stack=0;
  unsigned code(unsigned i)const{return (item[i]>>8)&2047u;}
  unsigned saved(unsigned i)const{return item[i]>>19;}
  unsigned age(unsigned i,unsigned t)const{return item[i]?uint8_t(t-item[i]):0;}
  void see(unsigned c,unsigned r,unsigned y,uint32_t k){
    const unsigned g=families[c],j=k&31;
    if(j<20&&item[j]&&uint8_t(k-item[j])>=192)
      item[j]=(item[j]&~255u)|uint8_t(k-192);
    item[g]=uint8_t(k)|((1+c)<<8)|((1+2*r+y)<<19);
    chain=prior==g+1?uint8_t(std::min(255,int(chain)+1)):1;
    prior=g+1;
    stack=(stack<<6)|((g+1)*2+y);
    pulse=(pulse<<2)|((unsigned(r>=256)!=unsigned(y))<<1)|y;
  }
};
'''+old[old.index('struct State\n{'):]
    return s.replace('trail.see(c,r,0,','trail.see(c,r,y,').replace('|(2+2*c);','|(2+2*c+y);').replace('sizeof(State)<=256','sizeof(State)<=384')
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
#include "E103/Model.h"
namespace e103 {{
const char revision[]="{tag}";
const unsigned modelId={hex(sig)};
}}
#if JVET_BJUT_ATG_E103
#include "E103/State.h"
namespace e103 {{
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
def codeA(tag,phase,name):
    route,sig,banks=getinput(phase,name);assert route==2
    z,refs=expanded()
    old=(frozen2/common/'E102Engine.cpp').read_text()
    body=old[old.index('unsigned State::request'):old.index('  case 0: {')]
    data=bytearray();book=[]
    for g,bank in enumerate(banks):
        use=set();calls=[];start=len(data);bias=0
        for low,scale,key,v in bank:
            assert len(key)==5 and len(v)==32
            bias+=low
            t=[(a-low)>>scale for a in v];assert all(0<=i<8 for i in t)
            address=' | '.join(comparisons(b,k,c) for b,(k,c) in enumerate(key))
            calls.append(f'    d+=term<{scale}>({len(data)},{address});\n')
            data+=sum(x<<(3*j)for j,x in enumerate(t)).to_bytes(12,'little')
            use.update(k for k,c in key)
        slot=[5,10,11,12,13,17].index(g)if g in [5,10,11,12,13,17]else -1
        block='  case '+str(g)+': {\n'+declarations(use,z,refs)+f'    int d={bias};\n'+''.join(calls)+f'    return project<{slot}>(a.r,d);\n  }}\n'
        body+=re.sub(r'z\[(\d+)\]',r'q\1',block)
        book.append(dict(group=g,packets=len(bank),tests=5*len(bank),bias=bias,offset=start,slot=slot))
    src=intro(tag,sig)+'alignas(64) static constexpr uint8_t cells[]={\n'
    for k in range(0,len(data),24):src+='  '+','.join(str(x)for x in data[k:k+24])+',\n'
    src+='''  0
};
template<unsigned S> inline int term(unsigned base,unsigned address){
  const unsigned pos=3*address, i=base+(pos>>3);
  const unsigned word=cells[i]+(unsigned(cells[i+1])<<8);
  return int(((word>>(pos&7))&7u)<<S);
}
'''+optimize(body)+'  }\n  return raw;\n}\n}\n#endif\n'
    put(common/'E103Engine.cpp',src);put(dest/'State.h',state())
    write(R/tag/'version.json',json.dumps(dict(tag=tag,phase=phase,model=name,sps=sig,route=route,design='A'),indent=1));dump(R/tag/'shape.csv',book)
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
    bootstrap()
    codeA('A1','Renew','r7');build('A1')


