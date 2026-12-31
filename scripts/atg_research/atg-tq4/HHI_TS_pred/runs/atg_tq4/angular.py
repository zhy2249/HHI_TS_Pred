from local import charge
from profile import *
def load(k,final=True):
    d=R/'orbit'/k;p=R/'orb_eval'/k
    if final:
        assert sha(p/'stream.bin')==cat[k]['sha256']==jsonfile(p/'receipt.json')['hash']
        assert sha(p/'shadow.csv')==jsonfile(p/'receipt.json')['shadow']
        assert sha(d/'costs.csv')==jsonfile(d/'receipt.json')['cost']
    c=np.loadtxt(d/'costs.csv',delimiter=',',skiprows=1)
    pos=np.r_[0,np.cumsum(np.loadtxt(d/'sizes',dtype=int))]
    assert pos[-1]==len(c)
    if not (p/'shadow.csv').exists():return []
    from collections import defaultdict
    tab=defaultdict(list)
    f=(p/'shadow.csv').read_bytes().splitlines(keepends=True)
    if len(f)<=1:return []
    v=np.loadtxt(f[1:]if f[-1].endswith(b'\n')else f[1:-1],delimiter=',',ndmin=2)
    r=0
    while r<len(v):
        t=int(v[r,0]);n=pos[t]-pos[t-1]
        if r+n>len(v):
            assert not final;break
        q=v[r:r+n]
        a=c[pos[t-1]:pos[t]]
        assert int(q[0,4])==0 and q[-1,4]==n-1 and q[-1,0]==t
        assert np.array_equal(q[:,6],a[:,16]) and q[0,2]==a[0,15]
        r+=n;tab[t].append(tuple(q[:,5]))
    if final:assert len(tab)==len(pos)-1,(len(tab),len(pos)-1)
    native=[]
    for t,ds in tab.items():
        a=c[pos[t-1]:pos[t]];one=a[0];lam=one[15]
        rho=lam/np.exp2((one[6]-3.)/3.-2)
        H=np.array(sorted(set(ds)))
        J=H/lam+a[:,14];raw=a[:,16]/lam+a[:,14]
        L=np.arange(1,len(a),7)
        assert np.all(a[L,11]==0)and np.all(a[L+6,11]==14)
        ui=J[:,L].argmin(1);old=J[:,L].min(1);I=np.arange(len(H))
        jt=[0,8,10,11,12,13,14]
        m=dict(case=k,id=t,tr=int(one[19]),ctu=int(one[2])//128+int(one[3])//128*((int(source_width[k])+127)//128),intra=int(one[7]),K=int(one[8]),q=int(one[6]),rho=round(rho,5),visits=len(ds),unique=len(H),
          oldGain=(J[:,0]-old).mean())
        for i,md in enumerate(jt[1:],1):
            name=str(md);idx=L+i
            new=J[:,idx].min(1);ni=J[:,idx].argmin(1)
            diff=old-new
            m['gain'+name]=diff.mean();m['min'+name]=diff.min();m['max'+name]=diff.max()
            m['raw'+name]=raw[L].min()-raw[idx].min()
            if md in [10,11,14,12,8]:
               m['fixed'+name]=(J[:,0]-J[:,idx[0]]).mean()
               m['dR'+name]=(a[idx[ni],14]-a[L[ui],14]).mean()
               m['dD'+name]=(H[I,idx[ni]]-H[I,L[ui]]).mean()
               m['dEq'+name]=m['dD'+name]/lam
               assert abs(m['gain'+name]+m['dR'+name]+m['dEq'+name])<1.e-6
               m['switch'+name]=(J[I,idx[ui]]-new).mean()
               m['moved'+name]=float((ni!=ui).mean())
        native.append(m)
    if final:save(p/'stats.csv',native)
    return native
source_width={k:source(k)['TQ_W']for k in keys}
def main(fin):
    rows=[]
    for k in keys:
        a=load(k,fin)
        if not a:continue
        print(k,len(a))
        for class0,test in [('all',lambda v:True),('low',lambda v:v['rho']<.25),('medium',lambda v:.25<=v['rho']<.37),('high',lambda v:v['rho']>=.37),('NST',lambda v:0<v['tr']<4),('MTS',lambda v:v['tr']>4),('plain',lambda v:v['tr']==0),('single',lambda v:v['K']==1),('many',lambda v:v['K']>=2)]:
           b=[v for v in a if test(v)]
           if not b:continue
           sums={name:sum(q[name]for q in b)for name in list(a[0])[8:]}
           vals=[sums['gain'+str(z)]for z in [8,10,11,12,13,14]]
           if class0 in ('all','low','medium','high'):print(class0,len(b),np.round(vals,1))
           rows.append(dict(case=k,region=class0,n=len(b),bits=cat[k]['bits'],**sums))
    if fin:save(R/'angular.csv',rows)
if __name__=='__main__':main('final'in sys.argv)
