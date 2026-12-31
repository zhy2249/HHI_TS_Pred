from rates104 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('fixed104')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'fixed104',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
        for sc,k,n,p in sources(scopes):assert len(rows(root/'priced'/k/'complete.csv'))==n*len(paths)
        study([(m,f'{tag}/streams/{m}',j)for m,mode,j in paths],tag+'/'+sub,[k for k,h in sets.items()if set(h).issubset(scopes)])
    sync()
def seal(tag,paths,extra=None):
    p=R/tag
    z=dict(modes=paths,fit=FITTING,development=DEV,screen=PRIMARY,validation=CHECK,hashes={m+'/'+str(g)+'.code':sha(p/m/(str(g)+'.code'))for m,_,_ in paths for g in range(20)},extra=extra)
    z['rules']={m:sha(p/m/'rules')for m,_,_ in paths}
    f=p/'plan.json'
    if f.exists():assert json.loads(f.read_text())==json.loads(json.dumps(z))
    write(f,json.dumps(z,indent=1));sync()





from dag103 import atoms,decode
def run():
    root=R/'Contract';root.mkdir(exist_ok=True)
    known=json.loads((R3/'teach/seal.json').read_text())
    for v in (R/'teach').iterdir():assert sha(v)==known[v.name]
    full=[32,21,18,13,15,16,12,15,3,16,29,6,8,19,15,9,6,8,9,10]
    light=[15,9,7,4,6,5,3,3,2,7,9,1,0,3,6,3,1,4,2,3]
    small=[20,12,11,8,7,8,6,6,2,10,15,2,2,10,8,2,3,5,5,4]
    low=[11,5,6,3,3,2,0,0,2,4,5,0,0,1,5,0,0,3,1,0]
    g0=lambda x:[n if i<4 else 0 for i,n in enumerate(x)]
    strategies=[('split',20,g0(full),g0(light)),('bare',20,small,low),('small',21,small,low),('plain',20,full,light),('path',21,full,light),('clock',22,full,light),('lag',23,full,light),('row',24,full,light),('label',25,full,light),('ceiling',21,full,full)]
    write(root/'assign',''.join(m+' '+str(mode)+' 4 '+' '.join(f'{k} {h}'for k,h in zip(n,p))+'\n'for m,mode,n,p in strategies))
    for m,mode,n,p in strategies:write(root/m/'rules',' '.join(map(str,p+[0]*20))+'\n')
    compile_cpp('contract_fit',['-DARITY=5'])
    subprocess.run([R/'contract_fit',R,'Contract'],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
    for name,_,_,_ in strategies:
        for i in range(4):
            assert sha(root/name/f'{i}.code')==sha(root/'path'/f'{i}.code') or name in ['ceiling','bare','small']
            for l,s,key,w in decode(root/name/f'{i}.code'):
                for k,v in key:assert not any(t.startswith(('trail.','p.','prev['))for t in atoms(k,i))
    seal('Contract',[(x[0],4,0x7001+j)for j,x in enumerate(strategies)],dict(fit=sha(T/'contract.h'),labels=sha(root/'assign')))
    replay('Contract')
if __name__=='__main__':run()
