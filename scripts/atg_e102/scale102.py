from rates102 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('prefix_replay')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'prefix_replay',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
        for sc,k,n,p in sources(scopes):assert len(rows(root/'priced'/k/'complete.csv'))==n*len(paths)
        study([(m,f'{tag}/streams/{m}',j)for m,mode,j in paths],tag+'/'+sub,[k for k,h in sets.items()if set(h).issubset(scopes)])
    sync()
def seal(tag,paths,extra=None):
    p=R/tag
    z=dict(modes=paths,fit=FITTING,development=DEV,screen=PRIMARY,validation=CHECK,hashes={m+'/'+str(g)+'.code':sha(p/m/(str(g)+'.code'))for m,_,_ in paths for g in range(20)},extra=extra)
    z['profiles']={m:sha(p/m/'rules')for m,_,_ in paths}
    f=p/'plan.json'
    if f.exists():assert json.loads(f.read_text())==json.loads(json.dumps(z))
    write(f,json.dumps(z,indent=1));sync()



def make():
    a=R/'Scale';paths=[]
    # Fit a high-grade static address set. Low-cost invocations reuse a prefix of identical cells.
    grid=[
    ('slow','wide',0,2,2),('grad','wide',0,2,4),('press','wide',1,2,4),('edge','wide',2,2,4),
    ('low','wide',1,3,6),('near','mid',1,2,4),('geom','wide',3,2,4),
    ('common','wide',0,1,1),('drop','wide',1,1,1),('blend','wide',2,1,2)]
    for name,mode,q,b,c in grid:
        d=a/name;d.mkdir(exist_ok=True,parents=True)
        rules=[]
        for i in range(20):
            f=R/'Useful'/mode/f'{i}.code';shutil.copyfile(f,d/f.name)
            k=int(f.read_text().split()[1])
            # Pressure-sensitive coefficient tails. Low-load rules have the same 52 bytes per block.
            def prefix(n):
                if n==1:return k
                if i==12:return 0
                if i in (11,16):return 0 if n>=4 else min(2,k)
                if i==13:return min(4,k)if n<4 else 0
                if i in (7,6):return min(4,k) if n<=2 else min(2,k)
                if i in (0,1,2,10):return max(4,k//n)
                return (k+n-1)//n
            rules.append((prefix(b),prefix(c)))
        write(d/'rules',str(q)+'\n'+''.join(f'{m} {h}\n'for m,h in rules))
        paths.append((name,2,0x5d01+len(paths)))
    seal('Scale',paths);replay('Scale')
if __name__=='__main__':make()
