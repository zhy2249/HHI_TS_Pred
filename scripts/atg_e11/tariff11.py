"""Pull the score on a complete observation back to the candidate's early information.
A finite backfit on a ridge objective with only the positions determined at DQ.
"""
from factory11 import *
import numpy as np
from dag103 import atoms
groups=[11,12,13,16] # unchanged final position in the splice family
def allowed(g,k):
    if k>=240:return False
    extra={'n.size[0]','n.size[2]','n.size[3]','a.prediction'}
    if g==16:excl={'a.mass','a.occupied','a.hx','a.hy','a.xEnd','a.yEnd'}
    else:excl=set()
    return all(x in extra or (x.startswith('a.')and x not in excl|{'a.mask','a.fast','a.slow','a.rate_flag'})for x in atoms(k,g))
def design(f,g,bank):
    labels=np.zeros(len(f),'i')
    used={}
    for l,s,keys,vals in bank:
        word=np.zeros(len(f),'uint8')
        for i,(k,t)in enumerate(keys):word+=(f[:,k]<=t).astype('uint8')<<i
        labels+=np.asarray(vals,'i')[word]
        good=tuple(sorted(set((k,t)for k,t in keys if allowed(g,k))))
        if good:used[good]=None
    for k in used:
        col=np.zeros(len(f),'uint8')
        for i,(j,t)in enumerate(k):col+=(f[:,j]<=t).astype('uint8')<<i
        used[k]=col
    return labels,used
def fit(tag,name):
    z,refs=expanded()
    _,sig,banks=getinput('Orbit',name)
    root=R/'tariffs'/tag;root.mkdir(exist_ok=True,parents=True)
    stats=[]
    code='''#pragma once
#include "CommonLib/E11/Node.h"
namespace E11 {
struct Terms : e11::State {
unsigned rate(unsigned ctx, unsigned raw,const BinProbModel_Std&prob) const {
  using namespace e11;
  const Point a=point(*this,ctx,prob,raw);
  const unsigned g=families[a.c];
  [[maybe_unused]] const int r=a.r,w=this->a.lw,h=this->a.lh;
  [[maybe_unused]] const int x=a.x,y=a.y,u=a.xEnd,v=a.yEnd,s=a.position,N=a.span,k=a.kind;
  [[maybe_unused]] const int mass=a.mass,occ=a.occupied;
  switch(g){
'''
    weights=0
    for g in groups:
        def get(scope):
            if scope=='fit':
                a=np.memmap(R4/f'quad/fit/{g}.u16','<u2',mode='r').reshape(-1,241)
                b=np.memmap(R4/f'trail/{g}.u16','<u2',mode='r').reshape(-1,96)
                c=np.memmap(R/f'layer/{g}.u16','<u2',mode='r').reshape(-1,128)
                mask=a[:,5]==1;idx=np.flatnonzero(mask)
                idx=idx[::max(1,len(idx)//180000)]
                return np.c_[a[idx,:240],b[idx],c[idx]]
            a=np.memmap(R/'visit/dev'/f'{g}.block','<u2',mode='r').reshape(-1,386)
            v0=np.fromfile(R/'layer'/('dev'+str(g)+'.extra'),'<u2').reshape(-1,85)
            return np.c_[a[:,:384],v0[:,5:]][a[:,5]==1]
        labels,used=design(get('fit'),g,banks[g])
        tables={k:np.zeros(1<<len(k))for k in used}
        totals={k:np.bincount(j,minlength=len(tables[k]))for k,j in used.items()}
        intercept=float(labels.mean());resid=labels-intercept
        def loss():return (resid@resid+64*sum(x@x for x in tables.values()))/len(resid)
        l0=before=loss()
        for iteration in range(16):
            for k,j in used.items():
                resid+=tables[k][j]
                tables[k]=np.bincount(j,weights=resid,minlength=len(tables[k]))/(totals[k]+64)
                resid-=tables[k][j]
            a=resid.mean();resid-=a;intercept+=a
            assert loss()<=before+1e-8
            before=loss()
        packed={k:np.rint(x*16).astype('i')for k,x in tables.items()}
        assert all(np.max(np.abs(x))<32767 for x in packed.values())
        cutoff=round(16*intercept)
        for scope in ['fit','dev']:
            target,cols=(labels,used)if scope=='fit'else design(get(scope),g,banks[g])
            d=(cutoff+sum(packed[k][j] for k,j in cols.items())+8)>>4
            stats.append(dict(profile=tag,model=name,group=g,scope=scope,n=len(d),terms=len(packed),entries=sum(map(len,packed.values())),energy=float(np.mean(target**2)),risk=float(np.mean((d-target)**2)),rho=float(np.corrcoef(d,target)[0,1]),loss0=l0,loss=before))
            print(stats[-1],flush=True)
        fields={k for key in used for k,t in key}
        text='  case '+str(g)+': {\n'+declarations(fields,z,refs)+f'    int dx={cutoff};\n'
        for i,(k,d)in enumerate(packed.items()):
            index='|'.join(comparisons(j,q,t)for j,(q,t)in enumerate(k))
            text+='    static constexpr int16_t t'+str(i)+'[]={'+','.join(map(str,d))+'};\n'
            text+='    dx+=t'+str(i)+'['+index+'];\n'
            weights+=len(d)
        text+='    return e11::emit<2>(r,(dx+8)>>4);\n  }\n'
        code+=optimize(re.sub(r'z\[(\d+)\]',r'q\1',text))
    code+='''  default:return raw;
  }
}
void initialize(const TransformUnit&tu){
  e11::State::start();
  mode=1;
  const auto&cu=*tu.cu;
  a.qp=cu.slice->m_iSliceQp+64;
  a.lw=e11::bits(cu.Y().width);
  a.lh=e11::bits(cu.Y().height);
  a.mode=1+unsigned(cu.predMode);
  a.inter=!cu.slice->isIntra();
  a.merge=1+unsigned(cu.mergeFlag);
  a.affine=1+unsigned(cu.affine);
  evidence.prediction=e11::typeOf(cu);
  enterTU(tu.depth);
}
};
}
'''
    assert 'geometry['not in code and 'trail.'not in code
    write(root/'E11Rates.h',code);dump(root/'risk.csv',stats)
    write(root/'ready.json',json.dumps(dict(model=name,signature=sig,bytes=weights*2,sha=sha(root/'E11Rates.h'))));sync()
if __name__=='__main__':fit(*sys.argv[1:])
