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
    root=group('Taps')
    for _ in range(200):
        if (R/'quad/ready.json').exists():break
        time.sleep(3)
    for i,z in enumerate(json.loads((R/'quad/ready.json').read_text())):assert sha(R/'quad/fit'/f'{i}.u16')==z
    full=[32,21,18,13,15,16,12,15,3,16,29,6,8,19,15,9,6,8,9,10]
    rich=[36,21,21,14,14,16,13,16,4,18,32,6,8,24,20,10,6,9,7,8]
    light=[20,11,10,7,7,7,5,5,2,9,12,3,0,6,10,5,3,5,2,4]
    thin=[15,9,7,4,6,5,3,3,2,7,9,1,0,3,6,3,1,4,2,3]
    eff=[34,20,21,15,16,16,12,12,3,21,26,4,4,16,20,9,8,10,8,11]
    micro=[21,13,13,9,6,8,6,6,3,9,14,2,1,8,9,4,3,5,3,3]
    head=[14,7,8,6,4,4,2,3,2,5,6,0,0,2,6,2,2,3,1,1]
    a=[('flat',32,4,full,full),('near',30,4,full,full),('clock',31,4,full,full),
       ('deep',31,0,rich,rich),('core',31,5,rich,light),('cheap',30,5,eff,thin),
       ('first',34,5,eff,thin),('firstClock',35,5,rich,light),
       ('small',30,5,micro,head),('all',30,5,eff,light),('tiny',36,4,micro,head)]
    assert all(sum(n)<=304 for _,_,_,n,p in a)
    write(root/'assign',''.join(m+' '+str(mode)+' '+str(l)+' '+' '.join(f'{k} {h}'for k,h in zip(n,p))+'\n'for m,mode,l,n,p in a))
    for m,mode,l,n,p in a:write(root/m/'rules',' '.join(map(str,p+[0]*20))+'\n')
    compile_cpp('tap104',['-DARITY=5'])
    subprocess.run([R/'tap104',R/'quad','Taps'],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
    for name,_,_,_,_ in a:
        for i in range(3):
            for l,s,key,w in decode(root/name/f'{i}.code'):
                for k,v in key:assert not any(t.startswith(('trail.','p.','prev['))for t in atoms(k,i))
    for x,y in [('core','firstClock'),('cheap','first')]:
        for i in range(3):assert sha(root/x/f'{i}.code')==sha(root/y/f'{i}.code')
    seal('Taps',[(x[0],4,0x7101+j)for j,x in enumerate(a)],dict(fit=sha(T/'tapfit.h'),labels=sha(root/'assign'),taps=sha(T/'taps.inc')))
    assert (R/'quad/checked.json').is_file()
    replay('Taps')
if __name__=='__main__':run()
