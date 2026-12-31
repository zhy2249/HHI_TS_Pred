from geometry import *
def run():
 rows=[];example=False
 for k in main()+longlist('learn')+longlist('select')+longlist('eval'):
    x=np.load(C/(k+'.npy'));a=x[(x[:,6]==0)&(x[:,7]==0)]
    s=a[:,9];w=a[:,10];m=(a[:,14:17]+a[:,17:20])/2;d=(a[:,14:17]-a[:,17:20])/2
    p=(a[:,8].astype(int)&1)
    assert np.all(m[:,0]==m[:,2]) and np.all(d[:,0]==m[:,0])and np.all(d[:,2]==-m[:,2])
    r=a[:,14];delta=rr(r/8)*(1-2*p);new=d-delta[:,None]*np.array([1,0,-1])
    assert np.min(new[:,0])>0
    # Unlike the within-pair test, no alternative signs or indices here.
    gain=[]
    for b in [0,1]:
        k0,lo,hi,sign=compare(a,new,b)
        q=k0+sign*(hi-lo)
        inc=(new-d)*sign[:,None];e=a[:,20+3*b:23+3*b]-(m+sign[:,None]*d)
        assert np.allclose(q,w*(2*dot(inc,e)-dot(inc,inc)))
        gain.append(q)
    y=100*gain[0]/dem(k);late=100*gain[1]/dem(k)
    weights=[];shape=[];G=[];sh2=[]
    for v in [0,1]:
        t=p==v
        r0=np.zeros(len(y));r0[t]=y[t];weights.append(r0.sum())
        # The old label's implied optimal *fixed-word* contrast as a fraction of nominal G
        fit=(w[t]*s[t]*(a[t,20]-a[t,22])*r[t]).sum()/(w[t]*r[t]**2).sum() if t.any() else ''
        shape.append(fit)
        G.append(int(t.sum()));sh2.append(float(late[t].sum()))
    rows.append(dict(k=k,scope='real_transform_input'if k in main()else'projected_error',n=len(a),blocks=len(set(a[:,0])),phase0=G[0],phase1=G[1],fit0=shape[0],fit1=shape[1],eff=y.sum(),first=y[a[:,1]==0].sum(),positive=y[y>0].sum(),negative=y[y<0].sum(),eff0=weights[0],eff1=weights[1],late=late.sum()if k not in main()else'',bits=dem(k)))
    if not example and k==main()[0]:
        z=[]
        for i in (np.argmax(y),np.argmin(y)):
            z.append(dict(case=k,id=int(a[i,0]),poc=int(a[i,1]),low=int(a[i,5]),state=int(a[i,8]),sign=int(a[i,12]),slot=int(s[i]),G=int(r[i]),delta=int(delta[i]),XH=a[i,20],XL=a[i,22],weight=w[i],paid_gain=gain[0][i]))
        write('examples',z);example=True
 write('frozen_word',rows)
 for v in [rows[:4],rows[4:6],rows[6:],rows[-9:-1],rows[-1:]]:
    print(len(v),sum(r['n']for r in v),[(t,round(np.mean([q[t]for q in v]),5))for t in ['eff','first','positive','negative','fit0','fit1','late']if v[0][t]!=''])
if __name__=='__main__':run()
