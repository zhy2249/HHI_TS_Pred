from pools import *
def trial(k):
 a=directions(k);x=marks(k);ids=a['ids'];z=np.load(V/f'dev_{k}.npy');e=a['e'];w=100/load(wdir(k,3)/'meta.json')['bits']/a['lam'];N=len(x['K']);cols=[]
 for name in ('r','GTj','GTraw','O','balanced','constant','level'):
    v=a['r']/32 if name=='r'else z[names.index(name)].astype(float)/8
    H=np.bincount(ids,v*v)
    G=np.bincount(ids,v*e)
    W=np.bincount(ids,w*v*v)
    for marker in ('db','al','dm'):
        M=np.bincount(ids,v*a[marker])
        ratio=G/(1.e-12+H);score=M/(1.e-12+H)
        cols.append(dict(arm=name,feature=marker,h=W,g=ratio*W,x=score,occ=x['occ'],pc=x['pcj3'],level=x['level'],sz=x['sz'],gt=x['pj3'],sig=x['sig']))
 return cols
if __name__=='__main__':
 fields=[trial(k)for k in dev];output=[]
 for batch in zip(*fields):
    for spec in ['one','x','x gt','x occ','x sig','x pc','x gt occ sz']:
        moments=[];hi=0
        for b in batch:
            X=np.ones((len(b['h']),1))
            for label in spec.split():
                if label!='one':X=np.column_stack([X,b[label]])
            moments.append((X.T@(b['h'][:,None]*X),X.T@b['g']))
        def fit(V):
            H=sum(moments[i][0]for i in V);g=sum(moments[i][1]for i in V);return np.linalg.solve(H+np.eye(H.shape[0])*0.0001,g)
        def val(j,w):
            h,g=moments[j];return (2*g-h@w)@w
        w=fit(range(4))
        results=[val(j,fit([2,3]if j<2 else[0,1]))for j in range(4)]
        output.append(dict(feature=batch[0]['feature'],arm=batch[0]['arm'],design=spec,cv=st.mean(results),fit=st.mean(val(j,w)for j in range(4)),coef=' '.join('%.4f'%v for v in w),**dict(zip(dev,results))))
 write(V/'dual.csv',output)
 for t in ['r','GTj','GTraw','O','balanced','constant']:
    for row in sorted([r for r in output if r['arm']==t and r['design']=='x'],key=lambda r:-r['cv']):
        print(row['arm'],row['feature'],row['design'],'%.4f %.4f'%(row['cv'],row['fit']),row['coef'],' '.join('%.3f'%row[k]for k in dev))
