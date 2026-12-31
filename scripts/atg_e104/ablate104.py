from rates104 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    assert (R/'fixed104').is_file()
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'fixed104',(R if tag=='Whole'else R/'quad'),','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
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
def run(whole):
    tag='Whole' if whole else 'Deleted'
    root=group(tag)
    a=[('fullWalk',31)]if whole else [('firstOnly',37),('noClock',30),('noHistory',32),('noPoles',38),('noSpectrum',39)]
    spec=next(x for x in (R/'Axis/assign').read_text().splitlines()if x.startswith('wide ')).split()
    assert spec[1:3]==['31','0']
    write(root/'assign',''.join(n+' '+str(d)+' 0 '+' '.join(spec[3:])+'\n'for n,d in a))
    for m,d in a:write(root/m/'rules',(R/'Axis/wide/rules').read_text())
    subprocess.run([R/'rebuild',R if whole else R/'quad',tag],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    from dag103 import interface
    for m,d in a:
        for i in range(20):
            for _,_,key,v in decode(root/m/f'{i}.code'):
                for f,t in key:
                    t0={interface(z)for z in atoms(f,i)if z!='a.c'}
                    if d==39:assert 'frequency'not in t0
                    if d==38:assert 'context'not in t0
                    if d==32 or i<3:assert 'history'not in t0
                    if d==30:assert f<240
    seal(tag,[(x[0],4,(0x7701 if whole else 0x7601)+j)for j,x in enumerate(a)],dict(fit=sha(T/'rebuild.h'),assignment=sha(root/'assign')))
    replay(tag)
if __name__=='__main__':
    os.nice(10)
    compile_cpp('rebuild',['-DARITY=5'])
    run(False);run(True)

