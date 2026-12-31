from reach import *
from collections import defaultdict
import numpy as np
def allocate():
    a=R/'Useful'
    for _ in range(180):
        if (a/'measured.csv').is_file():break
        time.sleep(1)
    costs=defaultdict(float);hits=defaultdict(int)
    base={x['case']:int(x['bits'])for x in rows(R/'cases.csv')if x['scope']in FITTING}
    records=rows(a/'measured.csv')
    assert len(records)==20*7*len(base)
    for t in records:
        g,k=int(t['family']),int(t['k']);costs[g,k]+=float(t['relative_price'])/base[t['case']]
        if k==2:hits[g]+=int(t['n'])
    total=sum(hits.values());assert total==10465044
    # Include a charge for each activation, plus one per packet; independent of test set.
    # For deep inactive groups both prices and compute are identically zero.
    opts=(0,2,4,7,11,16,24,32);n=286;unit=64;w=21*unit
    grid=np.full((n+1,w+1),np.inf);grid[0,0]=0;dec=[];choice=[]
    def mass(g,k):return ((k+4)*hits[g]*unit+total-1)//total if k else 0
    for g in range(20):
        nxt=np.full_like(grid,np.inf);p=np.zeros_like(grid,dtype=np.uint8)
        for k in opts:
            h=mass(g,k)
            into=nxt[k:,h:];source=grid[:1+n-k,:1+w-h]+costs[g,k]
            where=source<into;np.minimum(into,source,out=into);p[k:,h:][where]=k
        dec.append(p);grid=nxt
    def record(name,d,limit):
        for g,k in enumerate(d):
            out=a/name/(str(g)+'.code');out.parent.mkdir(exist_ok=True)
            if k:shutil.copyfile(a/'menu'/str(k)/out.name,out)
            else:write(out,'4 0 6 4\n')
        choice.append(dict(name=name,avg_limit=limit,storage=52*sum(d)+1452,loss=sum(costs[g,k]for g,k in enumerate(d)),avg=sum(hits[g]*k for g,k in enumerate(d))/total,active=sum(hits[g]for g,k in enumerate(d)if k)/total,profile=' '.join(map(str,d))))
        print(name,limit,d,flush=True)
    for name,limit in [('tight',8),('cost',10),('near',12),('high',14),('mid',16),('wide',21)]:
        # Resolve ties deterministically by smaller model then smaller traffic.
        z=grid[:,:1+unit*limit];i,j=map(int,np.unravel_index(z.argmin(),z.shape))
        best=grid[i,j]
        v=[]
        for g in reversed(range(20)):
            k=int(dec[g][i,j]);i-=k;j-=mass(g,k);v.append(k)
        assert i==0 and j==0 and abs(sum(costs[g,k]for g,k in enumerate(v[::-1]))-best)<1e-8
        record(name,v[::-1],limit)
    record('full',[32]*20,0)
    dump(a/'frontier.csv',choice)
    seal('Useful',[(x['name'],2,0x5a01+i) for i,x in enumerate(choice)],dict(measured=sha(a/'measured.csv'),overhead=4,unit=unit))
    replay('Useful')
if __name__=='__main__':allocate()
