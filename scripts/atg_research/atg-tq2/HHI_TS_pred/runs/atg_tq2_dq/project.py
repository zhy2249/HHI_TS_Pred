from phases import *
def arrays(Z):
    y=Z[Z['u']==1]
    out=[]
    b=y['block'].astype(int);nz=np.bincount(b)
    mean=lambda v:np.bincount(b,weights=v)[b]/nz[b]
    a=y['flip'];d=abs(y['about']);delta=y['err'];w=1/y['bitscale']
    N=nz[b];one=a>0;two=a<0
    opp=y['opp'];L=y['left'];R=y['right']
    def f(v):return d*(v-mean(v))
    x=np.column_stack([d,d*a,f(a),f(L),f(R),f(opp),f(y['ctx']),f(y['gap']),f(y['neigh']),f(y['j']==0),f(y['j']==y['high']),f(y['upper']-y['lower'])])
    return x,delta,w
def prepare(grid):
    return [*profiles(grid)]
def fit(rows):
    x,e,w=[np.concatenate(v,axis=0)for v in zip(*(arrays(z)for k,z in rows))]
    dx=x*w[:,None];A=x.T@dx;B=dx.T@e
    b=B/np.maximum(1e-9,np.diag(A));print('vectors',x.shape,'coeff',np.round(b,4),'gains',np.round(B*b,3))
    for ix in [[0,1],[2],[0,1,2],[0,1,2,3,4,5],[0,1,6,7,8,9,10],[0,1,2,3,4,5,6,7,8,9,10]]:
        beta=np.linalg.solve(A[np.ix_(ix,ix)]+np.eye(len(ix))*1e-6,B[ix])
        print(ix,np.round(beta,4),round(B[ix]@beta,3))
if __name__=='__main__':fit(prepare(sys.argv[1:]or['main']))
