from rates11 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('integral11')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'integral11',R4/'quad',','.join(scopes),tag,R],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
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
def make(phase,specs,base):
    root=R/phase;root.mkdir(exist_ok=True)
    for loc,to in [('fit',R4/'quad/fit'),('trail',R4/'trail')]:
        if not (R/loc).exists():(R/loc).symlink_to(to,target_is_directory=True)
        assert (R/loc).resolve()==to
    lines=[]
    for name,mode,l,n,p in specs:
        assert len(n)==len(p)==20 and all(0<=y<=x<=48 for x,y in zip(n,p))
        lines.append(name+' '+str(mode)+' '+str(l)+' '+' '.join(f'{k} {h}'for k,h in zip(n,p))+'\n')
        write(root/name/'rules',' '.join(map(str,p+[0]*20))+'\n')
    write(root/'assign',''.join(lines))
    compile_cpp('budget11',['-DARITY=5'])
    subprocess.run([R/'budget11',R,phase],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    for name,_,_,n,_ in specs:
        for i in range(20):assert len(list(decode(root/name/f'{i}.code')))==n[i]
    seal(phase,[(s[0],4,base+j)for j,s in enumerate(specs)],dict(features=sha(T/'source11.h'),spatial=sha(T/'E11Graph.h'),fit=sha(T/'budget11.h'),targets=sha(root/'assign')))
    replay(phase)

if __name__=='__main__':
    os.nice(10)
    # Use the exact coefficient teachers of T1 without additional runtime information.
    buf=R/'sourceV';buf.mkdir(exist_ok=True)
    for g in range(20):
        z=R/('cues/model'if g in (10,11,12,13,16)else'teach')
        for ext in ['seal','f32','tests']:
            p=z/f'{g}.{ext}';link=buf/p.name
            if not link.exists():link.symlink_to(p)
            assert link.resolve()==p
    # The reference computation schedule is the existing K2 forecast layout.
    table=rows(R4/'K2/shape.csv');n,h=[list(map(int,[x[k]for x in table]))for k in ('packets','early')]
    assert len(n)==len(h)==20 and sum(h)<sum(n)
    # Let high-rate paths retain the K2 price budget. Higher-precision evaluation is limited to lower-rate slices.
    mid=[40,23,22,15,17,18,14,17,4,21,36,7,9,27,20,11,7,10,8,10]
    high=[48,34,32,20,24,28,20,22,6,28,42,11,15,40,31,15,10,16,14,16]
    make('Budget',[('common',80,6,n,h),('flags',81,6,n,h),('select',82,6,mid,h),('scaled',83,6,high,h)],0x82a0)

