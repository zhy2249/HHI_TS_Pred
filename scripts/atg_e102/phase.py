from rates102 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('phase_replay')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'phase_replay',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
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
    p=R/'Phase';p.mkdir(exist_ok=True)
    trial=[('index','index',1),('lean','index',2),('tri','index',3),('nocoef','index',4),('truth','all',1),('truth6','all',2),('second','halves',1),('static','halves',0),('fast','thin',1)]
    for m,old,o in trial:
        d=p/m
        if not d.exists():d.symlink_to(R/'Trial'/old,target_is_directory=True)
    seal('Phase',[(m,v,0x5301+i) for i,(m,k,v) in enumerate(trial)],dict(kind='15 response updates plus one publication'))
    replay('Phase')
if __name__=='__main__':
    if len(sys.argv)==1:probe()
    else:replay(sys.argv[1])

