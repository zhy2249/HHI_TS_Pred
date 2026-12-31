from rates103 import *
def replay(tag,groups=('dev','ce','extra')):
    root=R/tag
    spec=json.loads((root/'plan.json').read_text())
    paths=spec['modes'];assert len(set(p[0]for p in paths))==len(paths)
    for name,h in spec['hashes'].items():assert sha(root/name)==h
    write(root/'order.txt',''.join(f'{m} {mode}\n'for m,mode,num in paths))
    compile_cpp('price_replay')
    for sub,scopes in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        if sub not in groups:continue
        subprocess.run([R/'price_replay',R,','.join(scopes),tag],env=dict(clean(),OMP_NUM_THREADS='4'),check=True)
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
from allocation import library
from collections import defaultdict
def solve(folder):
    scale=16;charge=5
    base=R/'Allocation'
    src={x['case']:x for x in rows(R/'cases.csv')if x['scope'] in FITTING+DEV}
    opts=defaultdict(lambda:np.zeros(7))
    for m,name in enumerate(library):
        for x in rows(base/f'l{m}.csv'):
            c=src[x['case']]
            g,n,h,s,v,a,t=[int(x[k])for k in ['g','n','h','span','visits','hits','tables']]
            z=opts[g,m,n,h,s];cost=float(x['loss'])/int(c['bits'])
            dev=c['scope']in DEV
            if dev:z[1]+=cost/8
            else:
                z[0]+=cost/21;z[2]+=v;z[3]+=a;z[4]+=t;z[5]+=(t+charge*a)*(2 if c['qp']=='22'else 1)
                z[6]+=v*(2 if c['qp']=='22'else 1)
    normal=sum(next(o[2]for k,o in opts.items()if k[0]==g)for g in range(20))
    total=sum(next(o[6]for k,o in opts.items()if k[0]==g)for g in range(20))
    assert int(normal)==10465044
    plans=[];menu=[]
    for letter,allowed,limits in [
        ('c',{9,11,12,13},[(146,9),(222,10),(302,13),(302,17),(302,22)]),
        ('a',set(range(len(library))),[(146,9),(225,10),(302,9),(302,11),(302,13),(302,15),(302,17),(302,22)]),
        ('q',{8,9,10,11,12,13},[(240,10),(302,14),(302,20)])]:
        n=302;w=scale*max(z[-1] for z in limits)
        state=np.full((n+1,w+1),np.inf);state[0,0]=0;back=[]
        for g in range(20):
            raw=[(0,0,0.,-1,0,0)]
            for (gi,m,a,h,s),v in opts.items():
                if gi!=g or m not in allowed:continue
                c=float(v[0]*.55+v[1]*.45)
                wt=int(np.ceil(scale*v[5]/total))
                raw.append((a,wt,c,m,h,s))
            frontier=[];best=defaultdict(lambda:float('inf'))
            for k in sorted(raw):
                a,wt,c,m,h,s=k
                if c>=min(best[r] for r in range(wt+1)):continue
                best[wt]=c;frontier.append(k)
            dst=np.full_like(state,np.inf);act=np.zeros(state.shape,np.uint16)
            for i,(a,wt,c,m,h,s)in enumerate(frontier):
                if wt>w:continue
                old=state[:1+n-a,:1+w-wt]+c;slc=dst[a:,wt:]
                act[a:,wt:][old<slc]=i;np.minimum(old,slc,out=slc)
            back.append((frontier,act));state=dst
        for cap,ct in limits:
            label=letter+str(cap)+'k'+str(ct)
            z=state[:1+cap,:1+scale*ct]
            i,j=np.unravel_index(z.argmin(),z.shape);cost=z[i,j]
            rows0=[];offset=0;calls=hot=0
            for g in reversed(range(20)):
                lst,act=back[g]
                a,wt,c,m,h,s=lst[act[i,j]];i-=a;j-=wt;offset+=c
                if m>=0:
                    v=opts[g,m,a,h,s];calls+=v[4];hot+=v[3]
                rows0.append(dict(name=label,group=g,model=library[m]if m>=0 else 'off',full=a,short=h,span=s,price=c,occupancy=wt))
            assert i==j==0 and abs(cost-offset)<1e-10
            rows0.reverse();menu+=rows0
            for x in rows0:
                f=folder/label/(str(x['group'])+'.code');f.parent.mkdir(exist_ok=True,parents=True)
                if x['model']=='off':write(f,'4 0 5 3\n')
                else:shutil.copyfile(R/x['model']/f.name,f)
            write(folder/label/'rules',' '.join(str(x[k])for k in ['short','span']for x in rows0)+'\n')
            plans.append(dict(name=label,total=sum(x['full']for x in rows0),limit=ct,mean=calls/normal,active=hot/normal,price=cost))
            print(label,plans[-1])
    dump(folder/'policies.csv',menu);dump(folder/'estimates.csv',plans)
    return plans
if __name__=='__main__':
    out=R/'Selective';out.mkdir(exist_ok=True)
    assert (R/'Allocation/inputs.json').is_file()
    plans=solve(out)
    seal('Selective',[(z['name'],4,0x6d01+i)for i,z in enumerate(plans)],dict(optimizer=sha(T/'select103.py'),source=sha(R/'Allocation/inputs.json')))
    replay('Selective')
