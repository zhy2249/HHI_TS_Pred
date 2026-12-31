from measured import *
import math,itertools
def eva(k):
    z=np.loadtxt(R/'paths'/k/'costs.csv',delimiter=',',skiprows=1)
    orig=z[z[:,11]==0];n=len(orig)
    base=orig[:,16]/orig[:,15]+orig[:,14]
    g=z[:,16:]/z[:,15:16]+z[:,14:15]
    a=np.full((n,4,7),1.e30)
    np.minimum.at(a,(z[:,0].astype(int)-1,z[:,10].astype(int)),g)
    ref=a.min(1)[:,0]
    pct=lambda x:np.round(100*np.sum(x,axis=0)/float(cat[k]['bits']),5)
    print(k,n,'expanded base',pct(base-ref),'same',pct((orig[:,16:17]-orig[:,16:])/orig[:,15:16]),'new',pct(ref[:,None]-a.min(1)))
    rows=[]
    for rule in [(1,1,1,1),(1,2,1,2),(1,0,1,0),(3,0,3,0),(1,1,2,2),(3,3,0,0)]:
        best=a[:,np.arange(4),rule].min(1);rows.append(dict(case=k,N=n,marks=''.join(map(str,rule)),search_pct=pct(base-ref),step_pct=pct(ref-best),total_pct=pct(base-best)))
    rules=[]
    for rule in itertools.product([0,1,2,3,4],repeat=4):
        best=a[:,np.arange(4),rule].min(1)
        rules.append((pct(ref-best),rule))
    print('best oracle',max(rules),'dual+',max(t for t in rules if len(set(t[1]))>=2),'unrestricted',pct(ref-a.min((1,2))))
    print('coded',[(x['marks'],x['step_pct'])for x in rows])
    return rows
def price(k):
    z=np.load(R/'rays'/(k+'-offers.npy'));z=z[z[:,0]==1];n=len(z)
    b=sorted(z[:,7],reverse=True);u=np.arange(n+1)
    lg=np.array([math.log2(math.comb(n,int(j))) for j in u])
    rows=[]
    for fee in [3,4,5]:
        gain=np.cumsum([0.]+b)-fee*u-lg
        i=gain.argmax();rows.append(dict(case=k,N=n,span=z[:,6].sum(),free=sum(b),fee=fee,K=i,leftBits=gain[i],countBits=math.ceil(math.log2(n+1))))
    return rows
if __name__=='__main__':
 save(R/'directions.csv',sum([price(k)for k in keys],[]))
 save(R/'phase.csv',sum([eva(k)for k in keys],[]))
