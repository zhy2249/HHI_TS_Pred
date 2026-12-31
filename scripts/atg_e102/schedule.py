from reach import *
from collections import defaultdict
def solve():
    a=R/'Plan';a.mkdir(exist_ok=True)
    for i in range(120):
        if (R/'Arc/weights.json').exists():break
        time.sleep(3)
    assert (R/'Arc/weights.json').exists()
    compile_cpp('importance')
    with (a/'measured.csv').open('w')as f:subprocess.run([R/'importance',R,','.join(FITTING)],stdout=f,check=True)
    base={x['case']:int(x['bits'])for x in rows(R/'cases.csv')if x['scope']in FITTING}
    charges=defaultdict(float);visits=defaultdict(int)
    for v in rows(a/'measured.csv'):
        g=int(v['family']);k=int(v['k'])
        charges[g,k]+=float(v['relative_price'])/base[v['case']]
        if k==2:visits[g]+=int(v['n'])
    total=sum(visits.values());assert total==10465044
    opts=[0,2,4,7,11,16,24]
    # Cardinality, access and activation jointly constrain the optimal independent per-group choices.
    dp={0:[(0,0.,())]}
    for g in range(20):
        tmp=defaultdict(list)
        for s,l in dp.items():
            for k in opts:
                if k+s>360:continue
                c=visits[g]*k
                tmp[s+k]+=[(v+c,z+charges[g,k],b+(k,))for v,z,b in l if v+c<=16*total]
        dp={}
        for s,p in tmp.items():
            best=1e100;pool=[]
            for v,z,b in sorted(p):
                if z<best:
                    pool.append((v,z,b));best=z
            if pool:dp[s]=pool
        print(g,sum(map(len,dp.values())),flush=True)
    chosen=[]
    def take(name,cap,limit):
        loss,v,d=min((z,v,b)for s,l in dp.items()if s<=cap for v,z,b in l if v<=limit*total)
        size=52*sum(d)+1452
        print(name,round(v/total,3),sum(d),size,d,flush=True)
        chosen.append(dict(name=name,storage_limit=cap,avg_limit=limit,storage=size,avg=v/total,loss=loss,profile=' '.join(map(str,d))))
        for g,k in enumerate(d):
            to=a/name/f'{g}.code';to.parent.mkdir(exist_ok=True)
            if k:shutil.copyfile(R/'Arc/menu'/str(k)/to.name,to)
            else:write(to,'4 0 6 4\n')
    take('gate',286,10);take('front',286,13);take('quick',286,7);take('micro',128,5);take('cap',360,16)
    dump(a/'frontier.csv',chosen)
    seal('Plan',[(x['name'],2,0x5501+i)for i,x in enumerate(chosen)],dict(traffic=total,fit_price=sha(a/'measured.csv'),policy=sha(T/'schedule.py')))
    replay('Plan')
if __name__=='__main__':solve()
