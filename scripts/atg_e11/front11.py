from orbit11 import *
import prune11
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('front11')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'front11',R4/'quad',','.join(scopes),tag,R],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
        for sc,k,n,p in sources(scopes):assert len(rows(root/'priced'/k/'complete.csv'))==n*len(paths)
        study([(m,f'{tag}/streams/{m}',j)for m,mode,j in paths],tag+'/'+sub,[k for k,h in sets.items()if set(h).issubset(scopes)])
        sync()


if __name__=='__main__':
    while not (R/'timing/main/totals.csv').exists():time.sleep(5)
    os.nice(8)
    phase='Front'
    if not (R/phase/'resources.csv').exists():prune11.fit()
    paths=[('p'+str(v),4,0x8250+j)for j,v in enumerate(prune11.levels)]
    seal(phase,paths,dict(scale=1024,resources=sha(R/phase/'resources.csv')))
    replay(phase)

