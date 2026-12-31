from rates103 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('plus103')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'plus103',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
        for sc,k,n,p in sources(scopes):assert len(rows(root/'priced'/k/'complete.csv'))==n*len(paths)
        study([(m,f'{tag}/streams/{m}',j)for m,mode,j in paths],tag+'/'+sub,[k for k,h in sets.items()if set(h).issubset(scopes)])
    sync()
def seal(tag,paths,extra=None):
    p=R/tag
    z=dict(modes=paths,fit=FITTING,development=DEV,screen=PRIMARY,validation=CHECK,hashes={m+'/'+str(g)+'.code':sha(p/m/(str(g)+'.code'))for m,_,_ in paths for g in range(20)},extra=extra)
    f=p/'plan.json'
    if f.exists():assert json.loads(f.read_text())==json.loads(json.dumps(z))
    write(f,json.dumps(z,indent=1));sync()




def mature():
    for i in range(360):
        if (R/'teach/seal.json').is_file():break
        time.sleep(3)
    d=json.loads((R/'teach/seal.json').read_text());assert len(d)==60 and all(sha(R/'teach'/k)==v for k,v in d.items())
    write(R/'Renew/widths',(R/'Repeat/widths').read_text());compile_cpp('renewfit',['-DARITY=5'])
    subprocess.run([R/'renewfit',R,'Renew'],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
    seal('Renew',[(f'r{i}',2,0x6501+i)for i in range(8)],dict(teacher=sha(R/'teach/seal.json'),grammar=sha(T/'renewal.h')))
    replay('Renew')
if __name__=='__main__':mature()
