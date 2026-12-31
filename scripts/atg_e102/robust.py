from rates102 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('burst_replay')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'burst_replay',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
        for sc,k,n,p in sources(scopes):assert len(rows(root/'priced'/k/'complete.csv'))==n*len(paths)
        study([(m,f'{tag}/streams/{m}',j)for m,mode,j in paths],tag+'/'+sub,[k for k,h in sets.items()if set(h).issubset(scopes)])
    sync()
def seal(tag,paths,extra=None):
    p=R/tag
    z=dict(modes=paths,fit=FITTING,development=DEV,screen=PRIMARY,validation=CHECK,hashes={m+'/'+str(g)+'.code':sha(p/m/(str(g)+'.code'))for m,_,_ in paths for g in range(20)},extra=extra)
    z['policy']={m:sha(p/m/'rules')for m,_,_ in paths}
    f=p/'plan.json'
    if f.exists():assert json.loads(f.read_text())==json.loads(json.dumps(z))
    write(f,json.dumps(z,indent=1));sync()



import numpy as np
from collections import defaultdict
def solve():
    p=R/'Robust';p.mkdir(exist_ok=True)
    dataset=R/'Burst/measured.csv'
    records=rows(dataset)
    dev=p/'design.csv'
    if not dev.exists():
        with (p/'val.part').open('w')as f:subprocess.run([R/'priceburst',R,','.join(DEV)],stdout=f,check=True)
        (p/'val.part').rename(dev)
    hist=defaultdict(float);rate=defaultdict(int)
    src={x['case']:int(x['bits'])for x in rows(R/'cases.csv')if x['scope'] in FITTING}
    assert len(records)==len(src)*20*7*5
    for x in records:
        g,k,m=[int(x[y]) for y in ('family','k','rule')]
        hist[g,k,m]+=float(x['relative_price'])/src[x['case']]
        if k==2:rate[g,m]+=int(x['n'])
    # Independently measured on the old development split. Stop the original
    # training price from acquiring too many tables for low-occupancy families.
    learned=hist.copy()
    other={x['case']:int(x['bits']) for x in rows(R/'cases.csv')if x['scope'] in DEV}
    assert len(other)==8
    score=defaultdict(float)
    for x in rows(dev):
        g,k,m=[int(x[y]) for y in ('family','k','rule')]
        score[g,k,m]+=float(x['relative_price'])/other[x['case']]
    for u in learned:hist[u]=.35*learned[u]/len(src)+.65*score[u]/len(other)
    total=sum(rate[g,0] for g in range(20));assert total==10465044
    def weight(g,k,m):
        return ((k+5)*rate[g,m]*scale+total-1)//total if k else 0
    def build(kinds,levels):
        limit=286;w=max(levels.values())*scale
        z=np.full((limit+1,w+1),np.inf);z[0,0]=0;action=[]
        menu=[(0,0)]+[(k,m)for k in [2,4,7,11,16,24,32] for m in kinds]
        for g in range(20):
            a=np.full_like(z,np.inf);b=np.zeros(z.shape,np.uint8)
            for i,(k,m)in enumerate(menu):
                if m in (1,3) and g not in (10,11,12,13,16):continue
                if m in (2,4) and g not in (6,7,10,11,12,13,16):continue
                wt=weight(g,k,m)
                if wt>w:continue
                c=z[:1+limit-k,:1+w-wt]+hist[g,k,m]
                v=a[k:,wt:];sel=c<v
                b[k:,wt:][sel]=i;np.minimum(v,c,out=v)
            z=a;action.append(b)
        for label,cap in levels.items():
            a=z[:,:1+cap*scale];i,j=map(int,np.unravel_index(a.argmin(),a.shape))
            v=[];cost=z[i,j]
            for g in reversed(range(20)):
                k,m=menu[action[g][i,j]];v.append((k,m));i-=k;j-=weight(g,k,m)
            v.reverse()
            assert (i,j)==(0,0)and abs(sum(hist[g,k,m]for g,(k,m)in enumerate(v))-cost)<1.e-7
            for g,(k,m) in enumerate(v):
                out=p/label/(str(g)+'.code');out.parent.mkdir(exist_ok=True)
                if k:shutil.copyfile(R/'Useful/menu'/str(k)/out.name,out)
                else:write(out,'4 0 6 4\n')
            write(p/label/'rules',' '.join(str(m)for _,m in v)+'\n')
            data.append(dict(method=label,limit=cap,count=sum(k for k,m in v),cost=cost,mean=sum(rate[g,m]*k for g,(k,m)in enumerate(v))/total,active=sum(rate[g,m]for g,(k,m)in enumerate(v)if k)/total,alloc=' '.join(f'{k}/{m}'for k,m in v)))
            print(label,data[-1],flush=True)
    scale=64;data=[]
    build([0,1,3],{'cost7':7,'cost9':9,'cost11':11,'cost13':13,'cost16':16,'cost25':25})
    build([0,1,2,3,4],{'idle7':7,'idle9':9,'idle11':11,'idle13':13})
    dump(p/'frontier.csv',data)
    seal('Robust',[(a['method'],2,0x5c01+i)for i,a in enumerate(data)],dict(price=sha(dataset),design=sha(dev),overhead=5,unit=scale))
    replay('Robust')
if __name__=='__main__':solve()
