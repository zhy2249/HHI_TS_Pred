from rank import *
def tu(k):
 x=f6(k);q=x['q'];h=x['head'];ids=x['idx']
 agg=lambda a:np.bincount(ids,a,minlength=len(h))
 n=h[:,3]*h[:,4];nz=h[:,7]
 assert np.all(agg(q!=0)==nz)
 coverage=lambda a:np.bincount(ids,weights=a,minlength=len(h))
 O,M=x['O'],x['M'];explicit=x['sraw']>=0
 row=dict(n=n,K=nz,A=agg(abs(q)).astype(int),L=h[:,6],mode=h[:,15],pos=h[:,0],intra=h[:,8],point=np.arange(len(n)),w=h[:,3],h=h[:,4],
    visited=agg(explicit).astype(int),vic=agg((O>0)&(q==0)).astype(int),neighbours=agg((O>0)&(q!=0)).astype(int),mass=agg(np.maximum(0,M)).astype(int),
    X=agg((q!=0)&(x['j']>=4)).astype(int),excess=agg(abs(q)>1).astype(int),gt=agg(x['graw']>=0).astype(int),
    strong=agg((x['sraw']>=128)&(q==0)).astype(int),conf=agg((x['sraw']>=128)&(q!=0)).astype(int))
 return row
def bycell(k):
 x=f6(k);f=tu(k);ids=x['idx'];q=x['q'];nz=q!=0;r=x['sraw'];o=x['O'];m=x['M']
 labels={'F5':np.where(nz,2,-1),'F3':np.where(nz,2,np.where(r>=128,1,-1)),'S':np.where(nz,2,np.where(o>0,1,-1)),'NZ':np.where(nz,2,0),'prune':np.where(nz,3,-1),'NZ3':np.where(nz,3,0),'broad':np.where(nz,3,-2)}
 masks=np.stack(list(labels.values()))
 vals=synthesis(k,(masks*x['d']).clip(-32767,32767))
 v=directions(k);err=v['e'];out=v['out'];lam=v['lam']
 for pulse,(name,a)in zip(vals,labels.items()):
    z=pulse.astype(np.int32)
    u=np.sign(z)*((np.abs(z)+4)//8)
    u=np.clip(out+u,0,1023)-out
    gain=u*(2*err-u)
    f[name]=np.bincount(ids,gain/lam)
    f['sse'+name]=np.bincount(ids,gain).astype(int)
    if name=='F5':
        c=next(r for r in csvread(V/'local.csv')if r['key']==k and r['method']=='F2')
        assert abs(f[name].sum()-float(c['eqBits']))<1.e-6
 f['C']=f['n']*(np.log2(f['n'])+1)
 np.savez(F/(k+'_tu.npz'),**f);return f
def t(k):
 p=F/(k+'_tu.npz')
 if not p.exists():return bycell(k)
 return dict(np.load(p))
def rules(x):
 K,A,L,n=x['K'],x['A'],x['L'],x['n'];b=x['neighbours'];v=x['visited'];X=x['X']
 return dict(none=n<0,all=n>0,K2=K>=2,K3=K>=3,K5=K>=5,K9=K>=9,A3=A>=3,A5=A>=5,L2=L>=2,L4=L>=4,L8=L>=8,X1=X>=1,X2=X>=2,
    K16=K*16>=n,K32=K*32>=n,K64=K*64>=n,Kdensity=(K>=2)&(K*32>=n),V2=v>=2,V4=v>=4,V8=v>=8,nonisolated=b>0,cluster=b>1,strong=x['strong']>0,confidence=x['conf']>0,over=x['excess']>0)
def gain(k,g):return g.sum()*100/bits(k)
def screening(keys):
 rows=[]
 for k in keys:
    x=t(k);K=x['K'];n=x['n'];cost=x['C']
    for name,j in rules(x).items():
        rows.append(dict(key=k,condition=name,units=int(j.sum()),all_units=len(j),pixels=int(n[j].sum()),fraction=n[j].sum()/n.sum(),work=cost[j].sum()/cost.sum(),eq=gain(k,x['F5'][j]),loss=gain(k,x['F5'][~j]),BO=gain(k,x['F3'][j]),sparse_joint=gain(k,x['F5'][j])+gain(k,x['NZ'][~j])))
 write(F/'budget.csv',rows)
 for name in dict.fromkeys(z['condition']for z in rows):
    sel=[z for z in rows if z['condition']==name];print(name,*[round(st.mean(u[v]for u in sel),4)for v in ('work','eq','BO','sparse_joint')], 'minloss',round(max(u['loss']for u in sel),4))
 shelf=[]
 for name,fn in [('1',lambda z:z==1),('2',lambda z:z==2),('3:4',lambda z:(z>=3)&(z<=4)),('5:8',lambda z:(z>=5)&(z<=8)),('9:16',lambda z:(z>=9)&(z<=16)),('17+',lambda z:z>=17)]:
    res=[]
    for mode in ('F5','F3','S','NZ','prune','NZ3','broad'):
        vals=[gain(k,t(k)[mode][fn(t(k)['K'])])for k in keys]
        res.append('%.4f'%st.mean(vals));shelf.append(dict(stratum=name,action=mode,**dict(zip(keys,vals))))
    print(name,*res)
 write(F/'sparse.csv',shelf)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as pool:list(pool.map(bycell,dev))
 screening(dev)
