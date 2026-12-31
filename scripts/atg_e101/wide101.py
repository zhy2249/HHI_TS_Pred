from deploy101 import *
def inject():
    src=R/'versions/D1/HHI'/T1/'State.h';dest=W/T1/'State.h'
    h=(T/'trail.h').read_text()
    state=h[h.index('struct Trail'):h.index('  Gap read')].replace('int y,int k','int y,uint32_t k')+'};\n'
    body=src.read_text().replace('struct State\n{',state+'struct State\n{\n  Trail trail{};')
    body=body.replace('    memory.last=','    trail.see(c,r,y,memory.tick);\n    memory.last=')
    if dest.read_text()==body:return
    assert sha(dest)==sha(src)
    write(dest,body)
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
def emit(tag,sig,path,adaptive=True,mute=()):
    dim={"E":6,"F":7,"G":8}[path.parent.name]
    z,refs=expanded()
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
            assert len(ws)==1<<dim and max(map(abs,ws))<=44 and len(a)==2*dim
            if not any(ws):continue
            mask=[i for i in range(dim)if any(ws[j]!=ws[j^(1<<i)]for j in range(1<<dim))]
            key=[(a[2*i],a[2*i+1],i)for i in mask]
            used|={c for c,v,j in key if c not in quot}
            expr=' | '.join(predicate(*t)for t in key) or '0'
            at.append(f'    d+=coeff[{len(codes)}][{expr}];\n');codes.append(ws)
        while True:
            prev=len(used)
            for k in list(used):used|=refs(z[k])
            if len(used)==prev:break
        assert not any(112<=q<128 or q in quot or q<0 or q>=336 for q in used)
        part='  case '+str(g)+': {\n'
        for i in sorted(used):part+=f'    const uint16_t z[{i}]=uint16_t({z[i]});\n'
        part+='    int d=0;\n'+''.join(at)
        part+='    return respond(g,a.r,d);\n'if adaptive and g not in mute else '    feature=0;return twoFine(a.r,d);\n'
        body+=re.sub(r'z\[(\d+)\]',r'q\1',part)+'  }\n'
        costs.append(dict(group=g,packets=len(at),upper_tests=dim*len(at),used=len(used),source=n,bytes=((1<<dim)+4*dim)*len(at)))
    arr=',\n'.join('  {'+','.join(map(str,w))+'}'for w in codes)
    source=preamble+'alignas(64) static constexpr int8_t coeff[]['+str(1<<dim)+']={\n'+arr+'\n};\n'+body+'  }\n  return a.r;\n}\n} // namespace e101\n#endif\n'
    write(W/common/'E101Engine.cpp',source)
    dump(R/tag/'shape.csv',costs);sync()
    print(tag,len(codes),'worst-case table',((1<<dim)+4*dim)*len(codes)+1362,flush=True)
def inline(tag,group,choice):
    p=R/group
    spec=json.loads((p/'spec.json').read_text());idx=spec['methods'].index(choice)
    assert spec['active'][idx]==5
    for name,h in json.loads((p/'weights.json').read_text()).items():assert sha(p/name)==h
    emit(tag,spec['ids'][idx],p/choice)
    file=W/common/'E101Engine.cpp';s=file.read_text()
    s=s.replace('unsigned State::predict(const Point&a) {','''unsigned State::request(unsigned ctx,unsigned raw,const BinProbModel_Std& prob) {
  if(prev!=this->a.node){sample(region,*this);prev=this->a.node;}
  const Point a=point(*this,ctx,prob,raw);''')
    write(file,s)
    sync()

if __name__=='__main__':
    inject()
    inline(*sys.argv[1:])


