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



def fit():
    from prune11 import compact,fixed
    while not (R/'Front/extra/means.csv').exists():time.sleep(2)
    os.nice(9)
    phase='Joint';out=R/phase;out.mkdir(exist_ok=True)
    compile_cpp('jointfit11')
    subprocess.run([R/'jointfit11',R],check=True,env=dict(clean(),OMP_NUM_THREADS='2'))
    paths=[('p'+str(n),4,0x8260+j)for j,n in enumerate(prune11.levels)]
    stats=[];objective=[]
    for nm,_,sig in paths:
        d=out/nm;parent=R/'Front'/nm
        for a in ('rules','shape.csv'):shutil.copyfile(parent/a,d/a)
        source=(parent/'decision.rom').read_bytes()
        blob=bytearray(source[:fixed]);struct.pack_into('<H',blob,fixed-6,sig)
        offsets=struct.unpack_from('<21I',source,1362)
        for g in range(20):
            data=iter((d/f'{g}.code').read_text().splitlines());count=int(next(data))
            assert len(blob)==fixed+offsets[g]
            for _ in range(count):
                n=int(next(data));nodes=[list(map(int,next(data).split()))for p in range(n-1)]
                leaves=list(map(int,next(data).split()));assert len(leaves)==n
                rec=compact(nodes,leaves)
                assert rec[:4*n-3]==source[len(blob):len(blob)+4*n-3]
                blob.extend(rec)
            assert len(blob)==fixed+offsets[g+1]
            objective+=rows(d/f'{g}.csv')
        assert len(blob)==len(source)
        (d/'decision.rom').write_bytes(blob)
        item=next(t for t in rows(R/'Front/resources.csv')if nm=='p'+t['kib'])
        stats.append({k:item[k]for k in ['kib','size','trees','splits']}|{'sha':sha(d/'decision.rom')})
    dump(out/'objective.csv',objective);dump(out/'resources.csv',stats)
    seal(phase,paths,dict(scale=1024,objective=sha(out/'objective.csv'),resources=sha(out/'resources.csv')))
    replay(phase)
if __name__=='__main__':fit()

