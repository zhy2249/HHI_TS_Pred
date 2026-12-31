from install103 import *
import direct103
def stateflow():
    s=state()
    s=s.replace('#include "moment.h"', '#include "link103.h"\n#include "cell.h"')
    s=s.replace('  unsigned request(','''  unsigned limited(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);
  unsigned full(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);
  unsigned request(''')
    s=s.replace('Moment adjust','Cell adjust').replace('d=adjust[I].restore(d);','d=adjust[I].updateScore(d,4);').replace('adjust[slot].observe','adjust[slot].arrive')
    return s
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
    book=[];data=bytearray();body=''
    for i,sub in enumerate(['full','limited']):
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
    put(common/'E103Engine.cpp',source)
    strict=name.startswith('c')
    if strict:
        assert not {f for b in banks for _,_,key,_ in b for f,v in key}.intersection(direct103.instant|direct103.carrier)
    st=direct103.close(source)if strict else stateflow()
    obs=rename((frozen2/common/'E102/Observation.h').read_text())
    if strict:obs=obs.replace('auto v=m.getStateUsed(),u=m.getState();','auto u=m.getState();').replace('z.fast=v.first;z.slow=v.second;','')
    put(dest/'Observation.h',obs)
    st=st.replace('#include "link103.h"', '#include "chord.h"').replace('return parallel(r,d);','return emit<2>(r,d);')
    assert 'emit<2>(r,d)'in st
    put(dest/'State.h',st);put(dest/'cell.h',(T/'cell.h').read_text())
    put(dest/'chord.h',(T/'chord.h').read_text().replace('#include <algorithm>','#include <algorithm>\n#include <cstdlib>'))
    write(R/tag/'version.json',json.dumps(dict(tag=tag,phase=phase,model=name,sps=sig,route=route,design='D',strict=strict),indent=1));dump(R/tag/'shape.csv',book)
def emit(t,p,m):
    if (R/t/'decoded.csv').exists():return
    codeD(t,p,m);build(t)
if __name__=='__main__':
    for arg in sys.argv[1:]:emit(*arg.split('/'))



