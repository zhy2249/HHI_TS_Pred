from rates103 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('turn_replay')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'turn_replay',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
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
    # Freeze choices before independent outcomes. A stable one-word clock for each charged event.
    paths=[];z=[]
    root=R/'Turn';root.mkdir(exist_ok=True)
    for label,old,profile in [('s','Strict/s5','strict'),('d','Flow/d18','full'),('v','Visible/v4','native')]:
        for policy,(cut,span,mask,remember) in enumerate([(94,0,0,1),(94,32,0,1),(94,32,0,0),(94,16,1,1),(90,24,1,1),(94,32,2,1),(94,16,2,1),(94,0,2,1)]):
            dest=root/(label+str(policy));dest.mkdir(exist_ok=True)
            limits=list(map(int,(R/old/'rules').read_text().split()))
            for i in range(20):
                shutil.copyfile(R/old/f'{i}.code',dest/f'{i}.code')
                if mask:
                    other=[16,8,7,5,5,5,4,4,2,8,12,2,0,4,8,4,2,6,4,6]
                    if mask==2:other=[14,7,5,4,4,2,0,0,2,6,10,0,0,3,6,0,0,4,4,0]
                    limits[i]=min(limits[i],other[i])
            write(dest/'rules',' '.join(map(str,limits+[cut,span,remember]))+'\n')
            paths.append((dest.name,4,0x6b01+len(paths)))
            z.append(dict(name=dest.name,source=old,qp=cut,span=span,mask=mask,drop=remember))
    dump(root/'policy.csv',z)
    seal('Turn',paths,dict(policy=sha(root/'policy.csv')))
    replay('Turn')
if __name__=='__main__':run()
