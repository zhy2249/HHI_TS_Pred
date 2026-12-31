from sift import *
def obs(x):
 q=x['lev'];e=x['j']==x['L'];u=np.ones_like(q);l=x['j'];o=x['O'];m=x['M'];safe=lambda a:np.maximum(a,0)
 return dict(one=u,large=np.minimum(4,q-1),tall=np.minimum(9,q-1),state=x['st']&1,last=e*1,mid=(l>0)*1,first=(l==0)*1,high=(l>=4)*1,part=(l>=16)*1,dc=(l==0)*1,
    sparse=(x['nz']<=1)*1,
    O=o,M=np.minimum(m-o,6),
    C=x['ctx']//7,
    low=(o==0)*1,knots=(o<=2)*1,
    sg=np.maximum(x['sraw'],0)/512.,no=(x['sraw']<0)*1,gs=x['graw']/512.,
    g1=x['gw1']/512.,g3=x['gj3']/512.,s1=safe(x['sw1'])/512.,d1=(x['gw1']-x['graw'])/64.,d3=(x['gj3']-x['graw'])/64.,
    m1=(x['gw1']<128)*1,m3=(x['gj3']<128)*1,sd1=(safe(x['sw1'])-safe(x['sraw']))/64.,
    largeN=np.minimum(q,5)*(o>0),flat=np.minimum(np.maximum(l-1,0),4),outside=(l>=8)*1,
    # using coarse interval of r
    grp=(x['ctx']>=8)*1,sel=(q==1)*1,kg=(x['nz']>=4)*1)
models=dict(B='one large state last',P='one large state last high sparse',C='one large state last high sparse O M',R='one large state last high sparse O M gs sg',
    W='one large state last high sparse O M gs sg d1 sd1',J='one large state last high sparse O M gs sg d3',
    Q='one large state last high sparse O M g3 sg',K='one large O',Z='one large O sg',Z2='one large O gs sg',Z3='one large O g3 sg',
    F='one large O g3 sg high',V='one large O g3 sg high gs',H='one large O sg high',Simple='one O',Sig='one sg',Gt='one g3')
def project(x,ids,final=True,log=True):
 n=x['case'];y=x['delta'];X=obs(x);w=x['weight']*100/np.array([load(wdir(k,3)/'meta.json')['bits']for k in ids])[n]
 res=[]
 for tag,mask in models.items():
    pr=mask.split();u=np.stack([X[v]for v in pr],1).astype(float)
    C=[u[n==i].T@(u[n==i]*w[n==i,None]) for i in range(len(ids))]
    b=[u[n==i].T@(y[n==i]*w[n==i]) for i in range(len(ids))]
    def fit(indices):
        return np.linalg.solve(sum(C[i]for i in indices)+np.eye(len(pr))*.03,sum(b[i]for i in indices))
    def loss(z,i):return float((2*b[i]-z@C[i])@z)
    z=fit(range(len(ids)))
    q=[loss(fit([k for k in range(len(ids))if k//2!=i//2]),i)for i in range(len(ids))]
    s=[loss(z,i)for i in range(len(ids))]
    if log:print('%7s %+.4f %+.4f '%(tag,st.mean(q),st.mean(s)),*[round(a,4)for a in q], ' params /64',np.round(z*64,2))
    res.append(dict(field=tag,obs=mask,cv=st.mean(q),full=st.mean(s),coeff64=' '.join('%.6f'%a for a in z*64),**dict(zip(ids,q))))
 write(V/('project_display.csv'if final else'project_entry.csv'),res)
if __name__=='__main__':
 for final in (False,True):
    x=joint(dev,final);print('final',final);project(x,dev,final)
