from rates104 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('fixed104')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'fixed104',R/'quad',','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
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
def run():
    root=group('Axis')
    for _ in range(200):
        if (R/'quad/ready.json').exists():break
        time.sleep(3)
    for i,z in enumerate(json.loads((R/'quad/ready.json').read_text())):assert sha(R/'quad/fit'/f'{i}.u16')==z
    wide=[40,24,24,16,17,19,16,17,4,21,36,8,9,28,20,11,7,10,8,11]
    prior=[36,21,21,14,14,16,13,16,4,18,32,6,8,24,20,10,6,9,7,8]
    light=[21,12,9,6,9,8,6,4,2,10,12,3,0,5,8,4,2,4,3,3]
    dense=[27,16,16,10,14,11,10,9,3,16,15,3,0,7,14,8,4,7,5,7]
    mid=[30,17,16,11,12,13,11,9,3,15,23,3,3,12,14,7,4,6,5,8]
    a=[('ref',31,0,prior,prior),('wide',31,0,wide,wide),('flatQ',31,6,wide,wide),
       ('tail',31,7,wide,wide),('boost',31,8,wide,wide),('fast',31,6,wide,dense),
       ('direct',30,6,wide,dense),('power',31,6,mid,light),('lean',30,6,mid,light)]
    assert all(sum(n)<=349 and all(l<=w for l,w in zip(p,n)) for _,_,_,n,p in a)
    write(root/'assign',''.join(m+' '+str(mode)+' '+str(l)+' '+' '.join(f'{k} {h}'for k,h in zip(n,p))+'\n'for m,mode,l,n,p in a))
    for m,mode,l,n,p in a:write(root/m/'rules',' '.join(map(str,p+[0]*20))+'\n')
    compile_cpp('axis104',['-DARITY=5'])
    subprocess.run([R/'axis104',R/'quad','Axis'],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
    for name,_,_,_,_ in a:
        for i in range(3):
            for l,s,key,w in decode(root/name/f'{i}.code'):
                for k,v in key:assert not any(t.startswith(('trail.','p.','prev['))for t in atoms(k,i))
    seal('Axis',[(x[0],4,0x7401+j)for j,x in enumerate(a)],dict(fit=sha(T/'axisfit.h'),labels=sha(root/'assign'),taps=sha(T/'taps.inc')))
    assert (R/'quad/checked.json').is_file()
    replay('Axis')
if __name__=='__main__':run()

