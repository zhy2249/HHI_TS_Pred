from profile import *
from collections import defaultdict
def charge(k):return (len(read(P3/'price'/k/'prices.csv'))//3)+24
def inputs(k,finish):
    src=R/'banks'/k
    dest=R/'shadow2'/k
    if finish:
        confirm=jsonfile(dest/'receipt.json')
        assert confirm['hash']==cat[k]['sha256'] and confirm['shadow']==sha(dest/'shadow.csv')
    costs=np.loadtxt(src/'costs.csv',delimiter=',',skiprows=1)
    sets=defaultdict(list);group=np.loadtxt(src/'sizes',dtype=int)
    if not (dest/'shadow.csv').exists():return [],0
    rows=read(dest/'shadow.csv')
    if not rows:return [],0
    old=np.cumsum(np.r_[0,group])
    assert old[-1]==len(costs)
    i=0
    while i<len(rows)and None not in rows[i].values():
        j=int(rows[i]['id']);n=group[j-1];items=rows[i:i+n]
        if len(items)!=n or None in items[-1].values():
            assert not finish
            break
        assert int(items[-1]['id'])==j and int(items[-1]['mode'])==n-1 and int(items[0]['mode'])==0
        D=tuple(int(x['D'])for x in items);raw=np.array([int(x['raw'])for x in items])
        a=costs[old[j-1]:old[j]]
        assert np.array_equal(a[:,16],raw) and float(items[0]['lambda'])==a[0,15]
        sets[j].append((int(items[0]['bif']),*D));i+=n
    out=[]
    for j,v in sets.items():
        a=costs[old[j-1]:old[j]]
        H=np.array(sorted(set(v)),float)
        one=a[0];lam=one[15];name=int(one[19])
        y=H[:,1:];J=y/lam+a[:,14]
        idx=lambda m:np.where(a[:,11]==m)[0]
        prev=idx(0);fut=idx(6)
        assert len(prev)==len(fut)>0
        mini=lambda mask:J[:,mask].min(axis=1)
        a0=mini(prev);b0=mini(fut)
        const=J[:,0]-J[:,fut[0]]
        filt=lambda m,r:mini((a[:,11]==m)&((a[:,24]==r)|(a[:,24]==-1)))
        alt=filt(6,0)-filt(6,6)
        d0=filt(0,0)-filt(6,6)
        phy=a0-b0
        iA=np.argmin(J[:,prev],axis=1);iB=np.argmin(J[:,fut],axis=1)
        if not np.array_equal(a[prev,24:],a[fut,24:]):raise AssertionError(j)
        reprice=J[np.arange(len(J)),fut[iA]]-b0
        Araw=a[:,14]+a[:,16]/lam
        dbits=(a[fut[iB],14]-a[prev[iA],14]).mean()
        dD=(y[np.arange(len(J)),fut[iB]]-y[np.arange(len(J)),prev[iA]]).mean()
        assert abs(phy.mean()+dbits+dD/lam)<1.e-7
        out.append(dict(case=k,id=j,poc=int(one[1]),x=int(one[2]),y=int(one[3]),w=int(one[4]),h=int(one[5]),tr='DCTtag'if name==0 else 'MTS'if name>4 else 'NST',ibc=int(one[20]),K=int(one[8]),lam=lam,bif=int(H[0,0]),visits=len(v),distinct=len(H),n=len(prev),
            dD=dD,dR=dbits,rawOld=Araw[0]-Araw[fut[0]],fixed=const.mean(),raw=Araw[prev].min()-Araw[fut].min(),paired=phy.mean(),worst=phy.min(),best=phy.max(),regret=reprice.mean(),moved=(iA!=iB).mean(),dedicated=d0.mean(),alt=alt.mean(),baseline=(J[:,0]-a0).mean(),againstOld=(J[:,0]-b0).mean(),p5=(a0-mini(idx(5))).mean(),entry=(a0-mini(idx(8))).mean()))
    if finish:
        assert len(rows)==i
        save(dest/'local.csv',out)
    return out,sum(group>1)
def allrows(k,finish):
    z,n=inputs(k,finish)
    R0=int(cat[k]['bits'])
    f=charge(k)
    if finish:assert len(z)==n,(k,len(z),n)
    if not z:return []
    print(k,'of',n,len(z))
    out=[]
    for part in ['total','DCTtag','MTS','NST','IBC','woIBC']:
        u=[v for v in z if part=='total'or v['tr']==part or (part=='IBC'and v['ibc'])or (part=='woIBC'and not v['ibc'])]
        if not u:continue
        agg=['dD','dR','fixed','rawOld','raw','paired','worst','best','regret','moved','dedicated','alt','baseline','againstOld','p5','entry']
        v={k:sum(x[k]for x in u)for k in agg}
        out.append(dict(case=k,subset=part,N=len(u),cost=f if part=='total'else 0,reference=R0,extra=sum(x['distinct']>1 for x in u),visits=sum(x['visits']for x in u),bf=sum(x['bif']for x in u),**v,Geq=100*(v['paired']-(f if part=='total'else 0))/R0))
        if part=='total':print('G=%.4f'%out[-1]['Geq'],{t:round(v[t],2)for t in ['rawOld','fixed','raw','paired','dedicated','p5','entry','regret']})
    return out
if __name__=='__main__':
 fin='final'in sys.argv
 a=sum([allrows(k,fin)for k in keys],[])
 if fin:save(R/'local.csv',a)
