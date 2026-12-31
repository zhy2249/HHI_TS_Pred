from rates102 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('replay')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'replay',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
        for sc,k,n,p in sources(scopes):assert len(rows(root/'priced'/k/'complete.csv'))==n*len(paths)
        study([(m,f'{tag}/streams/{m}',j)for m,mode,j in paths],tag+'/'+sub,[k for k,h in sets.items()if set(h).issubset(scopes)])
    sync()
def seal(tag,paths,extra=None):
    p=R/tag
    z=dict(modes=paths,fit=FITTING,development=DEV,screen=PRIMARY,validation=CHECK,hashes={m+'/'+str(g)+'.code':sha(p/m/(str(g)+'.code'))for m,_,_ in paths for g in range(20)},extra=extra)
    f=p/'plan.json'
    if f.exists():assert json.loads(f.read_text())==json.loads(json.dumps(z))
    write(f,json.dumps(z,indent=1));sync()
def groups():
    root=R/'Trial'
    names=['all','dense','halves','thin','index','struct']
    for k in range(120):
        if (root/'weights.json').exists():break
        time.sleep(3)
    weights=json.loads((root/'weights.json').read_text())
    assert all(sha(root/name)==h for name,h in weights.items())
    modes=[(m,0,0x5201+i)for i,m in enumerate(names)]
    for i,(j,c,a) in enumerate([('slow','all',1),('noY','index',1),('delay','halves',1),('bias','all',2),('proxy','all',3),('quiet','struct',1),('lite','thin',1)]):
        if not (root/j).exists():(root/j).symlink_to(root/c,target_is_directory=True)
        modes.append((j,a,0x5211+i))
    seal('Trial',modes)
    replay('Trial')
if __name__=='__main__':
    if len(sys.argv)==1:groups()
    else:replay(sys.argv[1])
