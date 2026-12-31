"""Independent E11 code generation. All inputs are frozen and local."""
from deploy11 import *
from dag103 import decode as packed_rows
import re
frozen=R1/'versions/E2/HHI'
common=P('source/Lib/CommonLib');dest=common/'E11';original=frozen/common/'E101'
frozen2=R2/'versions/U1/HHI'
def put(path,value):
    path=W/path
    if not path.exists() or path.read_text()!=value:write(path,value)
e2=R3/'versions/E2/HHI'
def rename(s):
    return s.replace('E103','E11').replace('E10.3','E11').replace('e103','e11').replace('link103','link11')
def bootstrap():
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='codex/atg-e11'
    assert sha(e2/'E103-SHA256SUMS')==json.loads((e2.parent/'identity.json').read_text())['pack']
    for name in ('E11Mode.h','E11Field.h','E11Params.h'):
        src=W/common/name
        if src.is_file():
            backup=R/'lab-only/CommonLib/R1'/name;backup.parent.mkdir(exist_ok=True,parents=True)
            assert sha(src)==sha(R/'versions/R1/HHI'/common/name)
            src.rename(backup)
    changed=[]
    for line in (e2/'E103-SHA256SUMS').read_text().splitlines():
        h,s=line.split('  ',1)
        if s!='Makefile'and not s.startswith('source/'):continue
        if (W/s).is_file()and sha(W/s)==h:continue
        assert sha(e2/s)==h
        if s.endswith(('E103Engine.cpp','link103.h','moment.h')):continue
        x=rename((e2/s).read_text())
        if s.endswith('/Mode.h'):x=x.replace('"HHI_ATG_E102"}','"HHI_ATG_E102","HHI_ATG_E103","HHI_ATG_E104"}')
        if s.endswith('/Mode.h') or s.endswith('/TypeDef.h'):
            x=x.replace('HHI_ATG_E11','HHI_ATG_E11_POLICY')
        if s.endswith('encmain.cpp'):x=x.replace('profile=%d','policy=%d').replace('HHI_ATG_E11 setting','HHI_ATG_E11_POLICY setting')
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
    h=(T4/'trail.h').read_text().split('  Gap read')[1]
    for i,exp in re.findall(r'z\[(\d+)\]=([^;]+);',h):
        if int(i)<60:continue
        exp=exp.replace('z[g]','(stamp[g]?bits(k+1-stamp[g]):0)')
        exp=re.sub(r'z\[(\d+)\]',lambda m:'z['+str(240+int(m[1]))+']',exp)
        exp=re.sub(r'\b(stamp|code|saved|stack|chain|prior|pulse)\b',r'trail.\1',exp)
        exp=re.sub(r'\bk\b','p.tick',exp)
        z[240+int(i)]=exp
    assert len(z)==336 and all(k in z for k in range(336))
    for k in range(48):z[336+k]=f'ledger.read(a.c,g,p.tick)[{k}]'
    for k in range(80):z[384+k]=f'geometry[{k}]'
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
#include "E11/Model.h"
namespace e11 {{
const char revision[]="{tag}";
const unsigned modelId={hex(sig)};
}}
#if JVET_BJUT_ATG_E11
#include "E11/State.h"
namespace e11 {{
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
                    assert len(key)==5 and len(vec)==32 and all(f<464 and t<4096 for f,t in key)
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
    put(common/'E11Engine.cpp',source)
    fields={k for bank in banks for _,_,key,_ in bank for k,t in key}
    assert not any(i in fields for i in (1,34,100,101,104,106,107,108,109,110,111,196,198,199,204,206,207,228,229,304,305))
    assert not fields.intersection({16,19,33,196,197,200,201,230,234,235,301,304,305,308,328,333,*range(260,280),*range(315,321),20,23,24,27,28,31,*range(309,315),329,330,331})
    clock=any(240<=k<336 for k in fields)
    st=rename((R3/'versions'/('E1'if clock else 'E2')/'HHI'/common/'E103/State.h').read_text())
    if volume==list(map(len,banks)):
        st=re.sub(r'  unsigned limited[^;]+;\n','',st)
    extra=any(336<=k<384 for k in fields)
    graph=any(k>=384 for k in fields)
    st=st.replace('  uint8_t offset[2],cover[2];','  uint8_t pieces[2],half[2],offset[2],cover[2],thin[2],flags[2],support[2],narrow[2];').replace('  uint8_t bandL,bandA,fillL,fillA;','  uint8_t bandL,bandA,fillL,fillA,peaks[2],mean[2],strong[2],highest[2];').replace('sizeof(State)<=256','sizeof(State)<=640')
    st=st.replace('  unsigned mode=0;',('  std::array<uint8_t,80> geometry{};\n'if graph else '')+'  unsigned mode=0;')
    if extra:
        st=st.replace('#include "Mode.h"','#include "Mode.h"\n#include "source11.h"')
        st=st.replace('  unsigned mode=0;', '  posterior11::Source ledger{};\n  unsigned mode=0;').replace('    ++memory.tick;', '    ledger.commit(c,families[c],y,r,memory.tick);\n    ++memory.tick;')
    put(dest/'State.h',st)
    old=(R4/'versions/L1/HHI'/common/'E104/Node.h').read_text().replace('e104::','e11::').replace('namespace e104','namespace e11')
    if graph:old=old.replace('#include "State.h"','#include "State.h"\n#include "E11Graph.h"')
    key='  readNeighbours(s.evidence,left,above,cs,part);'
    assert key in old
    put(dest/'Node.h',old.replace(key,key+('\n  orbit::observe(s.geometry,left,above,part);'if graph else '')+('\n  s.ledger.enter();'if extra else '')))
    for part in ('Decoder','Encoder'):
        rel=P('source/Lib')/(part+'Lib')/('Bin'+part+'.cpp')
        raw=rename((e2/rel).read_text())
        path=rel.with_name('CABACReader.cpp'if part=='Decoder'else 'CABACWriter.cpp')
        node=rename((e2/path).read_text())
        anchor='    p.evidence={};'
        assert node.count(anchor)==1
        put(path,node.replace(anchor,anchor+('\n    p.ledger.enter();'if extra else '')+('\n    p.geometry={};'if graph else '')))
        if extra:
            if part=='Decoder':
                for val in ('bin,1','value,numBins','bins,numBins'):
                    k='  if (tsAudit) { tsAudit->ep('+val+'); }'
                    assert raw.count(k)==1
                    raw=raw.replace(k,k+'\n#if JVET_BJUT_ATG_E11\n  if(path.mode)path.ledger.bypass('+val+');\n#endif')
            else:
                for fn,pair in [('encodeBinEP(unsigned bin)','bin,1'),('encodeBinsEP(unsigned bins, unsigned numBins)','bins,numBins')]:
                    k='void BinEncoderBase::'+fn+'\n{';assert raw.count(k)==1
                    raw=raw.replace(k,k+'\n#if JVET_BJUT_ATG_E11\n  if(path.mode)path.ledger.bypass('+pair+');\n#endif')
        put(rel,raw)
    put(dest/'source11.h',(T/'source11.h').read_text().replace('tap+=__builtin_popcount(value);','tap+=__builtin_popcount(n>=32?value:value&((1u<<n)-1));'))
    put(dest/'E11Graph.h',(T/'E11Graph.h').read_text())
    write(R/tag/'version.json',json.dumps(dict(tag=tag,phase=phase,model=name,sps=sig,route=route,design='symbol',strict=True,clock=clock,graph=graph,extra=extra),indent=1));dump(R/tag/'shape.csv',book)
def lower(tag,phase,name,kind):
    codeD(tag,phase,name)
    _,_,banks=getinput(phase,name)
    packets=[(g,s,[(a-l) for a in v])for g,b in enumerate(banks)for l,s,key,v in b]
    # Spend at most 6000 B on active rows. Family widths are compile-time constants.
    cost=12*len(packets)+3
    direct=set()
    if kind=='byte':
        for g in (12,13,10,16,7,6,15,11,17,14):
            if cost+len(banks[g])*20<=6000:direct.add(g);cost+=len(banks[g])*20
    data=[];table={}
    for j,(g,s,v)in enumerate(packets):
        assert 0<=min(v) and max(v)<=112
        table[12*j]=(len(data),g in direct)
        if g in direct:data.extend(v)
        else:data.extend(sum((x>>s)<<(3*i)for i,x in enumerate(v)).to_bytes(12,'little'))
    data.extend([0,0,0]);assert len(data)==cost
    engine=common/'E11Engine.cpp'
    src=(W/engine).read_text()
    i=src.index('cells[]={')+len('cells[]={')
    j=src.index('};',i)
    src=src[:i]+'\n'+''.join('  '+','.join(map(str,data[k:k+24]))+',\n' for k in range(0,len(data),24))+src[j:]
    def call(m):
        s,base,x=m.groups();addr,byte=table[int(base)]
        if byte:return 'd+=cells['+str(addr)+'+('+x+')];'
        return 'd+=term<'+s+'>('+str(addr)+','+x+');'
    src,n=re.subn(r'd\+=term<(\d+)>\((\d+),(.*)\);',call,src)
    assert n>=len(packets)
    put(engine,src)
    v=R/tag/'version.json';meta=json.loads(v.read_text())
    meta.update(design='L',direct=sorted(direct),cells=cost)
    write(v,json.dumps(meta,indent=1));sync()

def compile_model(tag,name):
    if (R/tag/'decoded.csv').exists():return
    if not (R/'versions'/tag/'identity.json').exists():
        lower(tag,'Orbit',name,'byte')
        build(tag)
    path=R/tag/'streams'
    if not path.exists():path.symlink_to(R/'Orbit/streams',target_is_directory=True)
    write(R/tag/'order.txt',name+' 0\n')
    validate(tag,True,workers=2)
    validate(tag,False,workers=2)
if __name__=='__main__':
    for i in range(1200):
        if (R/'Orbit/extra/means.csv').is_file():break
        time.sleep(2)
    assert (R/'Orbit/extra/means.csv').is_file()
    for arg in sys.argv[1:]:
        if arg=='prepare':bootstrap()
        else:compile_model(*arg.split('/'))



