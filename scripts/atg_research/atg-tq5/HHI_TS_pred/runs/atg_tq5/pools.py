from carriers import *
def marks(k):
 x=events(k);I=x['bid'];N=len(list(word(k)))
 def add(a=None):return np.bincount(I,a,minlength=N)
 cnt=add();d=np.maximum(cnt,1)
 h=np.array([h for h,b in word(k)])
 a=x['lev'];l=x['j']
 mean=lambda z:add(z)/d
 info=dict(one=cnt*0+1,sz=np.log2(h[:,3]*h[:,4]),K=h[:,7],intra=h[:,8],first=(h[:,0]==0).astype(int),L=h[:,6],den=h[:,7]/(h[:,3]*h[:,4]),occ=mean(x['O']),sig=mean(np.maximum(0,x['sraw'])/512),tail=mean(l>=4),state=mean(x['st']&1),high=mean(a>1),unit=mean(a==1),level=mean(a.clip(max=5)),dc=mean(l==0),inter=h[:,0]>0)
 for g in ('raw','w1','j3'):
    p=x['g'+g]/512
    info['p'+g]=mean(p)
    info['u'+g]=mean(p-(a>1))
    info['v'+g]=mean((p-(a>1))*(l>0))
    info['pc'+g]=mean(p-x['graw']/512)
    info['freq'+g]=mean((l>0)*(0.375-p))
    info['n'+g]=mean(np.where(a==1,1-p,-p))
    info['s'+g]=mean(np.maximum(0,x['s'+g])/512)
    info['fine'+g]=mean((x['s'+g]-x['sraw'])/128)
    info['surp'+g]=mean(np.where(a==1,p,1-p))
    info['stop'+g]=mean(x['t'+g]/512)
 return info
def combine(keys):
 bag=[]
 for i,k in enumerate(keys):
    f=directions(k);ids=f['ids'];e=f['e'];N=ids[-1]+1
    u=marks(k);u.update(case=u['K']*0+i)
    w=100/load(wdir(k,3)/'meta.json')['bits']/f['lam']
    for name in ('db','al','dm','r'):
        b=f[name]
        u['h'+name]=np.bincount(ids,w*b*b)
        u['g'+name]=np.bincount(ids,w*b*e)
    bag.append(u)
 return {v:np.concatenate([r[v]for r in bag])for v in bag[0]}
def run():
 x=combine(dev);ids=x['case'];out=[]
 for carrier in ('db','al','dm','r'):
    h=x['h'+carrier];g=x['g'+carrier];index=ids//2
    for name in ['one','sz','K','L','den','first','occ','level','high','sig','pj3','pw1','praw','sj3','sw1','uraw','uj3','uw1','pcj3','pcw1','freqj3','nj3','surpj3','stopj3','finew1']:
        a=x[name].astype(float)
        if name in ('K','L'):a=np.log2(a+1)
        X=a[:,None]if name=='one'else np.stack((a*0+1,a),1)
        predictions=[]
        for j in [0,1,-1]:
            base=index!=j;co=np.linalg.solve(X[base].T@(X[base]*h[base,None])+np.eye(X.shape[1])*.001,X[base].T@g[base])
            z=X@co
            gain=z*(2*g-z*h)
            values=np.bincount(ids,gain)
            predictions+=list(values[j*2:j*2+2]if j>=0 else values)
        out.append(dict(arm=carrier,field=name,cv=st.mean(predictions[:4]),seen=st.mean(predictions[4:]),parameters=' '.join('%.4f'%b for b in co),**dict(zip(dev,predictions[:4]))))
    for row in sorted([r for r in out if r['arm']==carrier],key=lambda r:-r['cv'])[:7]:
        print(row['arm'],row['field'],'%.4f %.4f'%(row['cv'],row['seen']),row['parameters'],' '.join('%.3f'%row[k]for k in dev))
 write(V/'pooled.csv',out)
if __name__=='__main__':run()
