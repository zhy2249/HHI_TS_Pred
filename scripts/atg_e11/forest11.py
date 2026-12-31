from orbit11 import *
import math
def encode(g):
    ext=g in (10,11,12,13,16)
    base=R/('cues/model' if ext else 'teach')
    model=base/f'{g}.lgb'
    assert sha(model)==json.loads((base/f'{g}.seal').read_text())[model.name]
    drops={100,101,104,106,107,108,109,110,111,204,207,228,239,*range(112,128),*range(321,328)}
    idx=[i for i in range(512 if ext else 464)if i not in drops]
    a=[]
    for t in model.read_text().split('Tree=')[1:]:
        w=dict(x.split('=',1)for x in t.split('\n\n')[0].splitlines() if '='in x)
        n=int(w['num_leaves']);assert 2<=n<=26
        vals=[round(float(x)*1024)for x in w['leaf_value'].split()]
        assert len(vals)==n and max(map(abs,vals))<32768
        v=[]
        for i in range(n-1):
            f,b,l,r=[w[k].split()[i] for k in ['split_feature','threshold','left_child','right_child']]
            assert int(w['decision_type'].split()[i])==2
            v.append(f'{idx[int(f)]} {math.floor(float(b))} {l} {r}')
        a.append(str(n)+'\n'+'\n'.join(v)+'\n'+' '.join(map(str,vals))+'\n')
    assert 60<len(a)<=80
    return a
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('forest11')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'forest11',R4/'quad',','.join(scopes),tag,R],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
        for sc,k,n,p in sources(scopes):assert len(rows(root/'priced'/k/'complete.csv'))==n*len(paths)
        study([(m,f'{tag}/streams/{m}',j)for m,mode,j in paths],tag+'/'+sub,[k for k,h in sets.items()if set(h).issubset(scopes)])
        sync()

if __name__=='__main__':
    for _ in range(1200):
        if(R/'cues/nominal.csv').exists():break
        time.sleep(2)
    phase='Tree'
    paths=[('level'+str(v),4,0x8240+j)for j,v in enumerate([20,40,60,80])]
    for g in range(20):
        ss=encode(g)
        for j,(nm,_,_)in enumerate(paths):write(R/phase/nm/f'{g}.code',str(len(ss))+'\n'+''.join(ss))
    for j,(nm,_,_)in enumerate(paths):write(R/phase/nm/'rules',str(20*(j+1))+'\n')
    seal(phase,paths,{'leaf_scale':1024,'depth':[20,40,60,80]})
    replay(phase)


