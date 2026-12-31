from rates104 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('recur104')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'recur104',R/'quad',','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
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
def group(name):
    root=R/name;root.mkdir(exist_ok=True)
    link=R/'quad'/name
    if not link.exists():link.symlink_to(root,target_is_directory=True)
    return root
def run(name,model):
    root=group(name)
    for _ in range(440):
        if (R/'above/done.json').exists():break
        time.sleep(2)
    assert (R/'above/done.json').exists()
    src=R/'Taps'/model
    keys=['base','unit','half','twice','reverse','ordinary','keepSplit','nocal','bias','bare','linear','two','pade','taylor','bend','tangent']
    for k in keys:
        path=root/k
        if not path.exists():path.symlink_to(src,target_is_directory=True)
    seal(name,[(x,i,0x7301+i)for i,x in enumerate(keys)],dict(src=model,check=sha(T/'recur104.cpp')))
    replay(name)
    for sc,k,n,p in sources(DEV+PRIMARY+CHECK):
        for i in range(n):
            assert sha(R/name/'streams/base'/k/f'{i}.rbsp')==sha(R/'Taps/streams'/model/k/f'{i}.rbsp')
            assert sha(R/name/'streams/bare'/k/f'{i}.rbsp')==sha(p/f'{i}.rbsp')
if __name__=='__main__':run(*sys.argv[1:])


