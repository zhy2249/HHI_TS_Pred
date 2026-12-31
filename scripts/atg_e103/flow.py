from rates103 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('flow_replay')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'flow_replay',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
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




import numpy as np
from collections import defaultdict
options=[2,4,6,9,12,16,20,25,32]
levels=[0,1,2,3,4,6,9,12,16,20,25,32]
scale=32
def measurements(model):
    visits=defaultdict(int);cost=defaultdict(float);error=defaultdict(float)
    tab=rows(R/'Front'/(model+'.csv'))
    bases={e['case']:e for e in rows(R/'cases.csv')if e['scope']in FITTING+DEV}
    for x in tab:
        t=bases[x['case']];g,v,k,h=map(int,[x[l]for l in ['group','lane','limit','h']])
        price=float(x['delta'])/float(t['bits'])
        if t['scope']in FITTING:
            if k==h==2:visits[g,v]+=int(x['n'])
            cost[g,v,k,h]+=price/21
        else:error[g,v,k,h]+=price/8
    assert len(tab)==46400 and sum(visits.values())==10463028
    return visits,cost,error
def solve(model,target,programs,arm='Flow',alpha=.36):
    visits,cost,error=measurements(model)
    total=sum(visits.values())
    w=max(x[2] for x in programs)*scale;n=max(x[1]for x in programs)
    def price(g,k,h):
        a,b=(g,0,k,k),(g,1,k,h)
        return alpha*(cost[a]+cost[b])+(1-alpha)*(error[a]+error[b])
    def weight(g,k,h):
        mass=visits[g,0]*(k+5 if k else 0)+visits[g,1]*(h+5 if h else 0)
        return (mass*scale+total-1)//total
    z=np.full((n+1,w+1),np.inf);z[0,0]=0;actions=[]
    menu=[(0,0)]+[(k,h)for k in options for h in levels if h<=k]
    for g in range(20):
        a=np.full_like(z,np.inf);b=np.zeros(z.shape,np.uint8)
        for i,(k,h)in enumerate(menu):
            wt=weight(g,k,h)
            if wt>w:continue
            c=z[:1+n-k,:1+w-wt]+price(g,k,h)
            v=a[k:,wt:];sel=c<v
            b[k:,wt:][sel]=i;np.minimum(v,c,out=v)
        z=a;actions.append(b)
    for name,cap,limit in programs:
        a=z[:1+cap,:1+scale*limit]
        i,j=map(int,np.unravel_index(a.argmin(),a.shape))
        v=[];c=z[i,j]
        for g in reversed(range(20)):
            k,h=menu[actions[g][i,j]]
            v.append((k,h));i-=k;j-=weight(g,k,h)
        v.reverse();assert i==0 and j==0 and abs(sum(price(g,k,h)for g,(k,h)in enumerate(v))-c)<1.e-10
        home=R/arm/name;home.mkdir(exist_ok=True,parents=True)
        for g,(k,h) in enumerate(v):
            f=home/f'{g}.code'
            if k:shutil.copyfile(R/'Front'/model/str(k)/f.name,f)
            else:write(f,'4 0 5 3\n')
        write(home/'rules',' '.join(str(h)for k,h in v)+'\n')
        mean=sum(visits[g,0]*k+visits[g,1]*h for g,(k,h)in enumerate(v))/total
        chosen=sum(visits[g,0]*(k>0)+visits[g,1]*(h>0)for g,(k,h)in enumerate(v))/total
        print(name,round(mean,2),round(chosen,3),v)
        target.append(dict(name=name,model=model,limit=limit,capacity=cap,packets=sum(k for k,h in v),pressure=sum(h for k,h in v),avg=mean,active=chosen,loss=c,utility_weight=alpha,alloc=' '.join(f'{k}/{h}'for k,h in v)))
def run():
    rows0=[]
    for model,letter in [('f7','d'),('f8','p'),('f10','z')]:
        p=[(letter+str(i),304,i)for i in ([8,10,12,14,18,26]if model=='f7'else [10,14,22])]
        p.extend([(letter+'mini',146,9)])
        solve(model,rows0,p)
    dump(R/'Flow/budget.csv',rows0)
    seal('Flow',[(x['name'],4,0x6701+i)for i,x in enumerate(rows0)],dict(policy=sha(T/'flow.py')))
    replay('Flow')
if __name__=='__main__':run()
