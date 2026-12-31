from aggregate import *
from space import I
def signal(k,side='P'):
 z=dat(k,'coef');z=z[(z['side']==side)&(z['poc']>0 if side=='P'else z['poc']==0)]
 gids=dat(k,'angle')
 shifts={int(t['num']):t['U'] for t in gids if t['kind']=='tangent'}
 rows=[]
 for t in z:
    v=t['margin'];j=t['joint'];dc=int(t['dc']);unit=int(t['level']==1)
    rows.append([int(t['num']),int(t['pos']),t['error'],.57*2.**((t['cqp']+.25)/3),t['lambda_used'],2*dc+unit,np.log2(t['w']*t['h'])-6,int(t['nz']==1),v,j,t['diff'],t['unc']/(1+t['unc']),shifts.get(t['num'],0.),t['poc'],t['level']])
 return np.array(rows,float).reshape(-1,15)
def mat(z,experiment):
 count=len(z);grp=z[:,5].astype(int);g=(grp[:,None]==np.arange(4))*1.
 if experiment=='naive':return g[:,:1]
 T=np.column_stack([g,z[:,6:8]])
 if experiment=='base':return T
 m=z[:,8].copy()
 if experiment=='perm':
    for j in range(4):m[grp==j]=np.roll(m[grp==j],1)
 extra=[]
 if experiment not in ('U','pairU'):extra.append(m)
 if experiment in ('SJ','SJU','all'):extra.append(z[:,9])
 if experiment in ('U','SJU','all','pairU'):extra.extend([z[:,10],z[:,11]])
 if experiment in ('U','SJU','all'):extra.append(z[:,12])
 if experiment=='all':extra.extend([m*z[:,11],m*z[:,12]])
 return np.column_stack([T,*extra])
def predict(a,b,f):
 A=mat(a,f);B=mat(b,f);u=np.sqrt(a[:,3]/a[:,4])
 w=np.linalg.lstsq(A*u[:,None],a[:,2],rcond=1e-10)[0]
 return np.clip(B@w,-1,1)*np.sqrt(b[:,3]),w
methods=['base','pairU','U','perm','S','SJ','SJU','all']
def trials(trn,k,side,tag):
 rows=[];beta=[];group=[];fpoints=[]
 a=np.vstack([sig[t,side]for t in trn])
 s=sig[k,side]
 if not len(s):return [],[],[],[]
 Y=s[:,2];W=s[:,4];meta=label(k);mul=100/meta['bits']
 D=[]
 for f in methods:
    p,w=predict(a,s,f);D.append(p)
    for j,v in enumerate(w):beta.append(dict(fold=tag,title=meta['title'],qp=meta['qp'],side=side,model=f,param=j,value=v))
 pred=np.column_stack(D)
 gain=2*pred*Y[:,None]/np.sqrt(W[:,None])-pred**2/W[:,None]
 ng=len(methods);u=np.zeros((int(np.max(s[:,0]))+1,ng));chg=np.zeros((len(u),ng));pos=np.zeros_like(chg)
 index=0
 for num,(q,b,_,_)in enumerate(blocks(k)):
    if index>=len(s):break
    if num!=s[index,0]:continue
    w,h=q[3:5];l=index
    while index<len(s)and s[index,0]==num:index+=1
    idx=s[l:index,1].astype(int)
    y=(b[:,0]-b[:,1]-b[:,2]).astype(float)
    v=np.zeros((ng,w*h));v[:,idx]=pred[l:index].T*np.sign(b[idx,3])
    from space import cosine
    c=(cosine(h).T@v.reshape(ng,h,w)@cosine(w)).reshape(ng,w*h)
    assert np.max(abs(np.sum(c*(2*y-c),axis=1)/W[l]-gain[l:index].sum(axis=0)))<1e-6
    rot=np.sign(c)*np.floor(np.abs(c)+.5)
    u[num,:]=np.sum(rot*(2*y-rot),axis=1)/W[l]
    chg[num,:]=np.sum(rot!=0,1);pos[num,:]=(u[num,:]>0)
 assert index==len(s)
 for j,f in enumerate(methods):
    row=dict(**meta,side=side,fold=tag,model=f,n=len(s),blocks=len(set(s[:,0])),ceiling=(Y@Y)*mul,gain=mul*gain[:,j].sum(),relative=mul*(gain[:,j]-gain[:,0]).sum(),integer=mul*u[:,j].sum(),relative_int=mul*(u[:,j]-u[:,0]).sum(),pixels=int(chg[:,j].sum()),positive=int(pos[:,j].sum()),negative=int((u[:,j]<0).sum()),ordered=mul*(u[:,j]-u[:,methods.index('U')]).sum())
    rows.append(row)
    for poc in np.unique(s[:,13]):
        sel=s[:,13]==poc;idx=np.unique(s[sel,0].astype(int))
        fpoints.append(dict(title=meta['title'],side=side,fold=tag,qp=meta['qp'],model=f,poc=int(poc),base_eq=u[idx,0].sum(),gain_eq=u[idx,j].sum(),relative_eq=(u[idx,j]-u[idx,0]).sum()))
 for cell in (0,1,2,3):
    for sign in (-1,0,1):
        sel=(s[:,5]==cell)&(np.sign(s[:,8])==sign)
        if np.any(sel):group.append(dict(title=meta['title'],qp=meta['qp'],side=side,fold=tag,cell=cell,direction=sign,n=int(sel.sum()),avg_error=Y[sel].mean(),margin=s[sel,8].mean(),mse=np.mean(Y[sel]**2)))
 return rows,beta,group,fpoints
if __name__=='__main__':
 sig={(k,g):signal(k,g)for k in keys for g in (['P','I']if k not in long else ['P'])}
 results=[]
 for k in long:results.append(trials([x for x in long if x!=k],k,'P','cross32'))
 for k in test+long:
    for side in (['P']if k in long else ['P','I']):results.append(trials(dev,k,side,'from3'))
 for k in dev:
    for side in ['P','I']:results.append(trials([x for x in dev if label(x)['title']!=label(k)['title']],k,side,'cross3'))
 for idx,name in enumerate(['sign_cv','sign_weights','sign_group','sign_frame']):write(name+'.csv',[r for u in results for r in u[idx]])
 for r in csvread('sign_cv.csv'):
    if r['fold']=='cross32' or (r['fold']=='from3' and r['model']in('base','S','all')):
        print(r['title'][:3],r['side'],r['fold'],r['model'],r['n'],*['%.5f'%float(r[t])for t in ('gain','relative','integer','relative_int','ordered')])
