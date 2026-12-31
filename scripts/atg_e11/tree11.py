from factory11 import *
import spectrum11
def deploy_seed(tag):
    # The working tree may contain a frozen D1 experiment. Start from the verified B5 source.
    seed=R/'versions/B5/HHI'
    assert sha(seed/'E11-SHA256SUMS')==json.loads((seed.parent/'identity.json').read_text())['pack']
    for line in (seed/'E11-SHA256SUMS').read_text().splitlines():
        h,s=line.split('  ',1)
        if not s.startswith('source/'):continue
        if sha(seed/s)!=h:raise RuntimeError(s)
        if not (W/s).exists()or sha(W/s)!=h:put(P(s),(seed/s).read_text())
    for f in ('CommonLib/E11Frontier.h','CommonLib/E11Mode.h','EncoderLib/E11Decision.h','EncoderLib/E11Rates.h'):
        x=P('source/Lib')/f
        if (W/x).is_file():
            assert sha(W/x)==sha(R/'versions/D1/HHI'/x)
            q=R/'lab-only/decision'/x;q.parent.mkdir(exist_ok=True,parents=True)
            if q.exists():assert sha(q)==sha(W/x)
            (W/x).replace(q)
    for side,rel in [('D','DecoderLib/CABACReader.cpp'),('E','EncoderLib/CABACWriter.cpp')]:
        x=P('source/Lib')/rel
        put(x,spectrum11.insert((seed/x).read_text(),side))
    put(dest/'E11Spectrum.h',(T/'E11Spectrum.h').read_text())
    return seed
def enhanced(seed,body):
    p=dest/'State.h'
    s=(seed/p).read_text().replace('#include "Family.h"','#include "Family.h"\n#include "E11Spectrum.h"')
    s=s.replace('  unsigned mode=0;', '  refinement::Spectrum energy{};\n  unsigned mode=0;')
    put(p,s.replace('sizeof(State)<=640','sizeof(State)<=1024'))
def load(tag,phase,name):
    meta=json.loads((R/phase/'plan.json').read_text())
    _,_,sig=next(a for a in meta['modes']if a[0]==name)
    return meta,sig
def forest(tag,phase,name):
    meta,sig=load(tag,phase,name)
    seed=deploy_seed(tag)
    h=(original/'Observation.h').read_text().replace('namespace e101','namespace e11')
    h=h.replace('a.left,a.above','0,0').replace('e.lm,e.am','0,0')
    put(dest/'Observation.h',h)
    evidence=(original/'Evidence.h').read_text().replace('namespace e101','namespace e11')
    evidence=evidence[:evidence.index('struct Pulse')]+evidence[evidence.index('struct Memory'):]
    evidence=evidence.replace('  Pulse global{},local[20]{},pole[20]{};','')
    evidence=evidence[:evidence.index('    const int error=')]+evidence[evidence.index('    last=uint16_t(r)'):]
    evidence=evidence[:evidence.index(' auto pulse=')]+evidence[evidence.index(' int x=a.x'):]
    put(dest/'Evidence.h',evidence)
    put(dest/'Ages.h',(T4/'trail.h').read_text().replace('E101/Evidence.h','Evidence.h').replace('namespace e101','namespace e11'))
    st=(seed/dest/'State.h').read_text()
    st=st[:st.index('inline unsigned bits(')]+st[st.index('struct State\n'):]
    st=st.replace('#include "Family.h"','#include "Family.h"\n#include "E11Spectrum.h"\n#include "Ages.h"').replace('  unsigned mode=0;', '  refinement::Spectrum energy{};\n  unsigned mode=0;')
    st=st.replace('    trail.see(c,r,0,memory.tick);','    trail.see(c,r,y,memory.tick);')
    st=st.replace('    memory.history=(memory.history<<16)|(2+2*c);\n    memory.last=uint16_t(r);\n','')
    st=st.replace('    ++memory.tick;','    memory.observe(c,r,y);')
    st=st.replace('sizeof(State)<=640','sizeof(State)<=1024')
    put(dest/'State.h',st)
    limit=int((R/phase/name/'rules').read_text())
    nodes=[];first=[0];roots=[];shape=[]
    for g in range(20):
        path=R/phase/name/f'{g}.code'
        assert sha(path)==meta['hashes'][f'{name}/{g}.code']
        raw=iter(path.read_text().splitlines());nt=int(next(raw))
        for j in range(min(nt,limit)):
            n=int(next(raw));cuts=[list(map(int,next(raw).split()))for _ in range(n-1)]
            leaves=list(map(int,next(raw).split()));assert len(leaves)==n
            start=len(nodes)
            roots.append(start)
            def branch(x,k):
                if x<0:
                    assert -x<=n and -16383<=leaves[-1-x]<=16383
                    return leaves[-1-x]-16384
                assert k<x<n-1 and x-k<=25
                return x-k
            for k,(f,c,l,r) in enumerate(cuts):
                assert f<512 and not 112<=f<128 and 0<=c<=65535
                nodes.append((f,c,branch(l,k),branch(r,k)))
        first.append(len(roots))
        shape.append(dict(group=g,trees=min(nt,limit),nodes=len(nodes)-sum(q['nodes']for q in shape)))
    assert len(nodes)<65536
    lines=[intro(tag,sig),'struct Cut{uint16_t feature,threshold;int16_t l,r;};','static constexpr Cut decisions[]={']
    lines.extend('{'+','.join(map(str,x))+'},'for x in nodes)
    lines.extend(['};','static constexpr uint16_t roots[]={'+','.join(map(str,roots))+'};','static constexpr uint16_t starts[]={'+','.join(map(str,first))+'};'])
    lines.append(r'''
unsigned State::request(unsigned ctx,unsigned raw,const BinProbModel_Std&prob){
   if(!a.qp){slot=-1;return raw;}
   auto z=point(*this,ctx,prob,raw);
   int g=families[ctx];
   Region n;sample(n,*this);
   Input x{};materialise(x,z,n,memory);
   auto y=trail.read(z,memory.tick);auto q=ledger.read(ctx,g,memory.tick);
   std::array<uint16_t,512> f{};
   std::copy(x.begin(),x.end(),f.begin());
   std::copy(y.begin(),y.end(),f.begin()+240);
   std::copy(q.begin(),q.end(),f.begin()+336);
   std::copy(geometry.begin(),geometry.end(),f.begin()+384);
   if((g>=10&&g<=13)||g==16)std::copy(energy.a.begin(),energy.a.end(),f.begin()+464);
   int sum=0;
   for(int i=starts[g];i<starts[g+1];i++){
      const auto *d=decisions+roots[i];
      for(;;){
        const int jump=f[d->feature]<=d->threshold ? d->l:d->r;
        if(jump<0){sum+=jump+16384;break;}
        d+=jump;
      }
   }
   const int value=(sum+8)>>4;
   switch(g){
     case 5: return project<0>(raw,value);
     case 10:return project<1>(raw,value);
     case 11:return project<2>(raw,value);
     case 12:return project<3>(raw,value);
     case 13:return project<4>(raw,value);
     case 17:return project<5>(raw,value);
     default:return project<-1>(raw,value);
   }
}
}
#endif
''')
    put(common/'E11Engine.cpp','\n'.join(lines))
    write(R/tag/'version.json',json.dumps(dict(tag=tag,phase=phase,model=name,sps=sig,design='conditional',trees=len(roots),nodes=len(nodes),bytes=len(nodes)*8+2*len(roots)+42),indent=1))
    dump(R/tag/'shape.csv',shape)
def assemble(tag,phase,name):
    if (R/tag/'decoded.csv').exists():return
    if not (R/'versions'/tag/'identity.json').exists():
        forest(tag,phase,name)
        sync();build(tag)
    path=R/tag/'streams'
    if not path.exists():path.symlink_to(R/phase/'streams',target_is_directory=True)
    write(R/tag/'order.txt',name+' 0\n')
    validate(tag,True,workers=2);validate(tag,False,workers=2)
if __name__=='__main__':assemble(*sys.argv[1:])

