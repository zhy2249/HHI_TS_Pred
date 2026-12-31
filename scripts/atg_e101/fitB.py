from cohort import *
from collections import defaultdict
root=R/'B'
def plan():
    groups=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19]
    counts=rows(R/'fit/coverage.csv');total=sum(int(u['seen'])for u in counts)
    desc=[];pool=[(0,0.,())]
    # Training frequency prices, applied before CE evaluation. The hardware code for a zero route is absent.
    for g in groups:
        seen=int(counts[g]['seen']);options=[(0,0.,0)]
        for m in (1,3,6,12,20,32):
            file=root/'menu'/str(m)/f'{g}.value'
            idx,size,n,ell,plain=map(float,file.read_text().split());assert int(idx)==g and int(size)==int(counts[g]['sample'])and m==n
            price=(ell-plain)*seen/size
            desc.append(dict(family=g,support=seen,packets=m,loss_gap=price,visits=seen*m,bytes=88*m))
            options.append((seen*m,price,m))
        a=sorted((x+w,y+j,z+(k,))for x,y,z in pool for w,j,k in options if x+w<=23*total)
        pool=[];best=1.e20
        for u in a:
            if u[1]>=best:continue
            best=u[1];pool.append(u)
    dump(root/'menus.csv',desc)
    dump(root/'envelope.csv',[dict(ops=q,bpe=q/total,loss=loss,k=' '.join(map(str,v)))for q,loss,v in pool])
    mm=[]
    for label,n in [('peak',23),('mid',12),('fast',6),('small',3)]:
        entry=min((q for q in pool if q[0]<=n*total),key=lambda t:t[1]);q,loss,v=entry
        for g,k in enumerate(v):
            path=root/label/f'{g}.code';path.parent.mkdir(exist_ok=True)
            if k>0:shutil.copyfile(root/'menu'/str(k)/f'{g}.code',path)
            else:write(path,'3 0\n')
        mm.append(dict(method=label,budget=n,average=q/total,total=sum(v),bytes=88*sum(v)+1362,loss=loss,schedule=' '.join(map(str,v))))
        print(mm[-1],flush=True)
    dump(root/'modes.csv',mm)
def start():
    spec=dict(methods=['peak','mid','fast','small'],fit=FITTING,dev=DEV,assessment=PRIMARY,check=CHECK,code={f:sha(T/f)for f in ['scoreB.cpp','dictionary.py','features.cpp','fitB.py']},dictionary=sha(R/'dictionary/identity.json'),tags=['0x7301','0x7302','0x7303','0x7304'])
    if (root/'spec.json').exists():assert json.loads((root/'spec.json').read_text())==spec
    write(root/'spec.json',json.dumps(spec,indent=1));sync()
    compile_cpp('scoreB')
    subprocess.run(['taskset','-c','1,3,7,9,10,11',R/'scoreB',R,'B'],check=True,env=dict(clean(),OMP_NUM_THREADS='4'))
    plan()
    write(root/'weights.json',json.dumps({f'{m}/{g}.code':sha(root/m/f'{g}.code')for m in spec['methods']for g in range(20)}));sync()
    from eval101 import go
    go('B',['dev','ce','extra'])
if __name__=='__main__':start()
