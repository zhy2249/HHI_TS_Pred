from menu import *
def cells(x):
    K=x[:,13];E=x[:,18];S=x[:,17];span=x[:,12]+1
    return {
    'K':np.digitize(K,[2,4,8]),
    'mass':np.digitize(S*S/E,[2,4,8]),
    'span':np.digitize(span,[2,8,32]),
    'cover':np.digitize(K/span,[.25,.50,.75]),
    'atoms':(K>1)*2+(2*K>=span).astype(int),
    'parity':x[:,10].astype(int),
    'band':np.digitize(K/(x[:,4]*x[:,5]),[.0625,.125,.25]),
    'DC':2*(K>=4)+(x[:,22]!=0).astype(int)
    }
def tables(x,c,modes,kind=26):
    labs,ids=np.unique(x[:,0],return_inverse=True)
    n=len(labs);A=np.full((n,4,len(modes)),-1.e20)
    for a,m in enumerate(modes):
        sel=(x[:,11]==m)
        np.maximum.at(A[:,:,a],(ids[sel],c[sel]),x[sel,kind])
    return A
def compress(A):
    cut=A.min(2).max(1)
    keep=(A.max(2)>cut[:,None]+1.e-10)
    # constant rows have value cut; all other rows need to retain just the genuinely improving options
    return cut,np.maximum(0.,A-cut[:,None,None]),keep
def exact(A):
    cut,B,live=compress(A);i=np.nonzero(live.sum(1)>1)[0];n,nc,m=A.shape
    G=np.array(list(product(range(m),repeat=nc)),int)
    base=cut.sum()
    term=B[live.sum(1)==1].sum(0)
    val=term[np.arange(nc),G].sum(1)+base
    for j in i:
        c,=np.where(live[j]);val+=B[j,c,G[:,c]].max(1)
    p=val.argmax();ans=G[p]
    v=A[:,np.arange(nc),ans].max(1)
    assert abs(val[p]-v.sum())<1.e-6
    return v.sum(),ans,len(i),int(sum(live.sum(1)==0)),int(sum((A.max(2)>-1e10).sum(1)>1))
def explore(k,x):
    v,z=collapse(x);n=len(v);bits=int(cat[k]['bits']);lst=[]
    for cname,f in cells(x).items():
       for m in [(0,8,10,14),(0,8,11,12),tuple(acts)]:
          a=tables(x,f,m);value,b,live,con,amb=exact(a)
          # cross-evaluate the shortcut which assigns each block to its original group
          prior=f[(x[:,11]==0)&(x[:,24]==-1)]
          prior=prior[x[(x[:,11]==0)&(x[:,24]==-1),0].argsort()]
          assert len(prior)==n
          byword=a.max(1);summed=np.zeros((4,len(m)));np.add.at(summed,prior,byword);best=summed.argmax(1)
          naive=summed.max(1).sum();cost=a[:,np.arange(4),best].max(1).sum()
          fee=24+3+4*int(np.ceil(np.log2(len(m))))
          lst.append(dict(case=k,group=cname,alphabet='-'.join(map(str,m)),choice='-'.join(str(m[i])for i in b),N=len(v),amb=amb,live=live,constant=con,gross=value,pay=fee,pct=100*(value-fee)/bits,naive=naive,shortcut=cost,naive_choice='-'.join(str(m[i])for i in best)))
    print(k,len(x),[(z['group'],z['choice'],round(z['gross']),round(z['pct'],3))for z in lst if z['alphabet']=='0-8-10-14'])
    return lst
if __name__=='__main__':
 out=sum([explore(k,capture(k,'final'in sys.argv))for k in keys],[])
 if 'final'in sys.argv:save(R/'partition.csv',out)
