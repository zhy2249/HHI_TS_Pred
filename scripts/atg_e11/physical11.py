from rates11 import *
import numpy as np
plan=[('area',1),('band',2),('shared',3),('tail',4),('flat',20),('axis',8),('physical',15)]
def start():
    base=R/'Phys';base.mkdir(exist_ok=True)
    frozen=R/'physics/Aperture.h';routes=[(name,mode,0x8280+i)for i,(name,mode)in enumerate(plan)]
    identity=dict(modes=[list(v)for v in routes],digest=sha(frozen),data=sha(R/'physics/fit.json'),coefficients=sha(R/'physics/limit.json'))
    j=base/'plan.json'
    if j.exists():assert json.loads(j.read_text())==identity
    else:write(j,json.dumps(identity,indent=2))
    write(base/'order.txt',''.join(f'{a} {b}\n'for a,b,c in routes))
    compile_cpp('physical11',['-I'+str(R/'physics')])
    moments=[]
    for split,scopes,root,path in [('dev',DEV,R4/'quad','dev'),('ce',PRIMARY,R4/'quad','ce'),('extra',CHECK,R4/'quad','extra')]:
        subprocess.run([R/'physical11',root,','.join(scopes),'Phys',R],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
        for sc,k,n,p in sources(scopes):
            u=base/'priced'/k
            assert len(rows(u/'complete.csv'))==n*len(plan)
            for x in rows(u/'moments.csv'):moments.append(dict(scope=split,**x))
        study([(m,f'Phys/streams/{m}',j)for m,mode,j in routes],'Phys/'+split,[k for k,h in sets.items()if set(h).issubset(scopes)])
        sync()
    dump(base/'moments.csv',moments)
    slopes=[]
    for split in ['dev','ce','extra']:
        for i in range(8):
            a=[v for v in moments if v['scope']==split and int(v['cell'])==i]
            n,k,aa,ab,bb,ay,by=[sum(float(q[j])for q in a)for j in ['n','strata','AA','AB','BB','Ay','By']]
            x,y=np.linalg.lstsq([[aa,ab],[ab,bb]],[ay,by],rcond=None)[0]
            s=[float(q['Ay'])/float(q['AA'])for q in a if float(q['AA'])>1.e-6]
            slopes.append(dict(scope=split,index=i,n=int(n),cells=int(k),alpha=x,beta=y,positive=sum(z>0 for z in s),points=len(s)))
    dump(base/'slopes.csv',slopes);sync()
if __name__=='__main__':
    while not (R/'timing/next/totals.csv').exists():time.sleep(3)
    start()

