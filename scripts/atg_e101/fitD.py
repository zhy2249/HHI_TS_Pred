from metrics101 import *
from collections import defaultdict
base=R/'D'
def layouts():
    base.mkdir(exist_ok=True)
    prices=base/'adaptfit.csv'
    compile_cpp('train_alloc')
    with prices.open('w')as o:subprocess.run(['taskset','-c','10',R/'train_alloc',R,','.join(FITTING)],stdout=o,check=True)
    b={x['case']:int(x['bits'])for x in rows(R/'cases.csv')if x['scope']in FITTING}
    cost=defaultdict(float);traffic=defaultdict(int)
    for v in rows(prices):
        g,k=int(v['family']),int(v['packets'])
        cost[g,k]+=float(v['delta'])/b[v['case']]
        if k==1:traffic[g]+=int(v['events'])
    total=sum(traffic.values());assert total==10465044
    # Exact DP with two resources. Keep (table count, weighted reads) Pareto points at each table count.
    pool={0:[(0,0.,())]}
    for g in range(20):
        opts=defaultdict(list)
        for u,seq in pool.items():
            for k in (0,1,3,6,12,20,32):
                if u+k>420:break
                opts[u+k].extend((v+traffic[g]*k,a+cost[g,k],s+(k,))for v,a,s in seq if v+traffic[g]*k<=total*17)
        pool={}
        for j,line in opts.items():
            best=1.e30;out=[]
            for v,a,s in sorted(line):
                if a<best:
                    out.append((v,a,s));best=a
            if out:pool[j]=out
        print(g,len(pool),sum(map(len,pool.values())),flush=True)
    selected=[]
    def choose(m,cap,limit):
        a,v,j,s=min((a,v,j,s)for j,line in pool.items()if j<=cap for v,a,s in line if v<=limit*total)
        selected.append(dict(method=m,table_budget=cap,packet_budget=limit,mean=v/total,cost=a,storage=88*j+1362+20,counts=' '.join(map(str,s))))
        for g,k in enumerate(s):
            f=base/m/f'{g}.code'
            if k:
                f.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(R/'B/menu'/str(k)/f.name,f)
            else:write(f,'3 0\n')
    choose('edge',350,15);choose('center',350,10);choose('short',290,7);choose('bound',420,17)
    dump(base/'menu.csv',selected)
    for item in selected:print(item,flush=True)
    spec=dict(methods=[x['method']for x in selected],active=[5]*4,ids=list(range(0x7501,0x7505)),assign=sha(T/'fitD.py'),costs=sha(prices),labels=FITTING)
    write(base/'spec.json',json.dumps(spec,indent=1))
    write(base/'weights.json',json.dumps({str(p.relative_to(base)):sha(p)for p in sorted(base.glob('*/*.code'))},indent=1))
    sync()
def reprice(tag):
    home=R/tag
    spec=json.loads((home/'spec.json').read_text());names=spec['methods']
    for k,h in json.loads((home/'weights.json').read_text()).items():assert sha(home/k)==h
    write(home/'order.txt',''.join(f'{name} {t}\n'for name,t in zip(names,spec['active'])))
    compile_cpp('probeD')
    for label,tags0 in [('dev',DEV),('ce',PRIMARY),('extra',CHECK)]:
        subprocess.run(['taskset','-c','3,7,10,11',R/'probeD',R,','.join(tags0),tag],env=dict(clean(),OMP_NUM_THREADS='3'),check=True)
        study([(name,tag+'/streams/'+name,j)for name,j in zip(names,spec['ids'])],tag+'/'+label,[s for s,group in sets.items()if set(group).issubset(tags0)])
    print('done',flush=True)
if __name__=='__main__':layouts();reprice('D')
