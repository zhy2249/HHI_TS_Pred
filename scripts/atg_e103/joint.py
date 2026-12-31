from rates103 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('joint')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'joint',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
        for sc,k,n,p in sources(scopes):assert len(rows(root/'priced'/k/'complete.csv'))==n*len(paths)
        study([(m,f'{tag}/streams/{m}',j)for m,mode,j in paths],tag+'/'+sub,[k for k,h in sets.items()if set(h).issubset(scopes)])
    sync()
def seal(tag,paths,extra=None):
    p=R/tag
    z=dict(modes=paths,fit=FITTING,development=DEV,screen=PRIMARY,validation=CHECK,hashes={m+'/'+str(g)+'.code':sha(p/m/(str(g)+'.code'))for m,_,_ in paths for g in range(20)},extra=extra)
    f=p/'plan.json'
    if f.exists():assert json.loads(f.read_text())==json.loads(json.dumps(z))
    write(f,json.dumps(z,indent=1));sync()




def run():
    root=R/'Joint';root.mkdir(exist_ok=True)
    modes=['raw','polarity','twice','four','sign','coupled','slowDC','fastDC','gain2','gain4','fast','slow','steep','flat','octet','quad']
    options=[(m,2+8*i)for i,m in enumerate(modes)]+[('all',1),('none',0),('all2',17)]
    for m,k in options:
        if not(root/m).exists():(root/m).symlink_to(R/'Renew/r7',target_is_directory=True)
    seal('Joint',[(n,j,0x6601+i)for i,(n,j)in enumerate(options)],dict(engine=sha(T/'joint.h')))
    replay('Joint')
if __name__=='__main__':run()
