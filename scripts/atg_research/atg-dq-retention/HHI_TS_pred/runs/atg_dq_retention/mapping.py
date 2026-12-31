from polarity import *
def evaluate(k):
    p=R/'control2'/k;arms=np.load(p/'pol.npz')['cols'].T
    ix={int(a['visit']):a for a in read(p/'pol.csv')}
    n=len(ix);cube=np.full((n,4,3),np.inf);wt=np.empty(n)
    j=0
    for v,a in visits(k,'control2',True):
        vid=int(v['visit'])
        if vid not in ix:continue
        record=ix[vid];off=int(record['offset']);num=int(record['n']);wt[j]=float(record['weight'])
        u=a[a[:,2]<=3];t=arms[off:off+num]
        assert len(u)==num and np.array_equal(t[:,1],u[:,24])and np.array_equal(t[:,2],u[:,23])
        y=t[:,1:2]/32768 + t[:,2:5]/float(record['lam'])
        end=u[:,3].astype(int);end[0]=int(v['originalEnd']);assert np.all((end>=0)&(end<4))
        np.minimum.at(cube[j],end,y)
        j+=1
    assert j==n
    np.savez_compressed(p/'cube.npz',cost=cube,weight=wt)
    fees=100/int(cat[k]['bits']);base=cube[:,:,0].min(1)
    rows=[]
    for z in itertools.product(range(3),repeat=4):
        score=base-cube[:,np.arange(4),z].min(1)
        rows.append(dict(case=k,rule='r'+''.join(map(str,z)),eqBits=score@wt,netPct=score@wt*fees))
    return rows
if __name__=='__main__':
 a=sum([evaluate(k)for k in hold],[])
 save(R/'terminal_mapping.csv',a)
 for k in hold:
    t=[v for v in a if v['case']==k]
    print(k,sorted(t,key=lambda z:z['netPct'],reverse=True)[:3])
