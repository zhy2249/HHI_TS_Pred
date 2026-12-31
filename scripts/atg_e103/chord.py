from rates103 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('chord_replay')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'chord_replay',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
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





def run():
    root=R/'Chord';root.mkdir(exist_ok=True)
    methods=[]
    for key,src in [('direct','Flow/d18'),('early','Strict/s5'),('light','Visible/v4')]:
        for i in range(6):
            label=key+str(i)
            if not(root/label).exists():(root/label).symlink_to(R/src,target_is_directory=True)
            methods.append((label,4+8*i,0x6c01+len(methods)))
    compile_cpp('proofchord')
    with (root/'finite.csv').open('w')as f:subprocess.run([R/'proofchord'],check=True,stdout=f)
    seal('Chord',methods,dict(link=sha(T/'chord.h')))
    replay('Chord')
if __name__=='__main__':run()
