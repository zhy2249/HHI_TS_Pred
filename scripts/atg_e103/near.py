from rates103 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('near_replay')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'near_replay',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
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




from direct103 import carrier,instant
from dag103 import atoms,decode
def run():
    root=R/'Near';root.mkdir(exist_ok=True)
    wide=[32,19,19,14,14,16,13,13,4,18,32,7,7,23,22,11,7,9,9,10]
    light=[16,8,7,5,5,5,4,4,2,8,12,2,0,4,8,4,2,6,4,6]
    mini=[19,10,11,8,5,7,6,6,3,9,16,3,3,10,8,3,4,5,4,5]
    low=[10,5,5,3,2,2,0,0,2,4,6,0,0,2,5,0,0,3,2,0]
    assert sum(mini)<=146
    specs=[
       ('n0',11,4,wide,light),('n1',12,4,wide,light),('n2',13,4,wide,light),
       ('n3',11,4,mini,low),('n4',12,4,mini,low),('n5',14,4,mini,low),
       ('n6',15,4,mini,low),('n7',11,2,mini,low),('n8',13,4,mini,low),
       ('n9',11,0,wide,wide)]
    write(root/'assign',''.join(f'{m} {a} {b} '+' '.join(f'{u} {v}'for u,v in zip(n,h))+'\n'for m,a,b,n,h in specs))
    for m,a,b,n,h in specs:write(root/m/'rules',' '.join(map(str,h))+' '+'0 '*20+'\n')
    compile_cpp('nearfit',['-DARITY=5'])
    subprocess.run([R/'nearfit',R,'Near'],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
    labels=instant|{20,23,24,27,28,31,*range(309,315),329,330,331}
    full={f'n.spectrum[{i}]'for i in range(4,14)}|{f'n.geo[{i}]'for i in [2,3,4,5,10,11,12,13,14,15]}
    for m,a,b,n,h in specs:
        for i in range(20):
            for _,_,key,v in decode(root/m/f'{i}.code'):
                for x,cut in key:
                    assert x not in carrier|instant,(m,x)
                    if a!=13:assert x not in labels,(m,x)
                    if a!=12:assert not atoms(x,i)&full,(m,x)
    seal('Near',[(x[0],4,0x6e01+i)for i,x in enumerate(specs)],dict(assignment=sha(root/'assign'),features=sha(T/'near.h')))
    replay('Near')
if __name__=='__main__':run()
