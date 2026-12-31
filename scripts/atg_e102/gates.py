from rates102 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('gate_replay')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'gate_replay',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
        for sc,k,n,p in sources(scopes):assert len(rows(root/'priced'/k/'complete.csv'))==n*len(paths)
        study([(m,f'{tag}/streams/{m}',j)for m,mode,j in paths],tag+'/'+sub,[k for k,h in sets.items()if set(h).issubset(scopes)])
    sync()
def seal(tag,paths,extra=None):
    p=R/tag
    z=dict(modes=paths,fit=FITTING,development=DEV,screen=PRIMARY,validation=CHECK,hashes={m+'/'+str(g)+'.code':sha(p/m/(str(g)+'.code'))for m,_,_ in paths for g in range(20)},extra=extra)
    f=p/'plan.json'
    if f.exists():assert json.loads(f.read_text())==json.loads(json.dumps(z))
    write(f,json.dumps(z,indent=1));sync()



def probe():
    root=R/'Gate';root.mkdir(exist_ok=True)
    tags=[('front','Plan','front'),('carrier','Basis','parallel'),('linked','Basis','linked')]
    arms=[]
    for label,src,k in tags:
        ns=range(10)if label!='carrier'else [0,3,4,5]
        for j in ns:
            name=f'{label}{j}'
            if not (root/name).exists():(root/name).symlink_to(R/src/k,target_is_directory=True)
            arms.append((name,2+8*j,0x5801+len(arms)))
    seal('Gate',arms,dict(availability=sha(T/'gate.h')))
    replay('Gate')
if __name__=='__main__':probe()

