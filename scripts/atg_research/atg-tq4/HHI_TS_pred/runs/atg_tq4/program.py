from forest import *
def parse(s,w,h):
 out=np.zeros((h,w),int)
 it=iter(s)
 def read(n):return int(''.join(next(it)for _ in range(n)),2)
 def part(x,y,W,H):
    k=0
    if read(1):
       if read(1):
          j=read(3);assert j!=4
          k=j+1 if j<6 else 7+16*(j-6)+read(4)
       else:
          assert max(W,H)>1
          if W>=H:part(x,y,W//2,H);part(x+W//2,y,W-W//2,H)
          else:part(x,y,W,H//2);part(x,y+H//2,W,H-H//2)
          return
    out[y:y+H,x:x+W]=k
 part(0,0,w,h);assert next(it,None)==None
 return out
def route(a,x):
 tag=np.tile(a,1)
 A=(a>=7)&(a<23);B=(a>=23)
 upper=A&(x[:,17]**2>=4*x[:,18]) | B&(x[:,12]>=7)
 sub=np.where(upper,(a-7)%4,((a-7)%16)//4)
 tag[a>=7]=np.array([0,1,2,6])[sub[a>=7]]
 return acts[tag]
def decision(k,ms='mean'):
 x=capture(k,True);z,H=make_table(k,x,ms)
 best,m,s=codes(k,z,H,[i for i in range(39)if i!=5],128)
 guide=source(k);w=(int(guide['TQ_W'])+127)//128;h=(int(guide['TQ_H'])+127)//128
 picture=parse(s,w,h)
 assert np.array_equal(picture[z[:,3].astype(int)//128,z[:,2].astype(int)//128],m)
 t=x[:,0].astype(int)-1
 which=route(m[t],x)
 feasible=which==x[:,11]
 assert np.array_equal(np.unique(t[feasible]),np.arange(len(m)))
 def winner(f):
    idx=np.nonzero(f)[0]
    order=np.lexsort((-x[idx,26],t[idx]))
    r=idx[order]
    return r[np.r_[True,np.diff(t[r])!=0]]
 orig=winner(x[:,11]==0);a=winner(feasible);freeze=winner(feasible&(x[:,24]==-1))
 def pick(a):return (x[a,0].astype(int)-1)*100+((x[a,24].astype(int)+1)*5+x[a,25].astype(int)+1)
 reprice=winner(feasible&np.isin(pick(np.arange(len(x))),pick(orig)))
 gain=x[a,26]-x[orig,26]
 assert abs(x[a,26].sum()-best-len(s))<1.e-6
 # For repeated visits, compare two single common choices (a and orig) at each occurrence.
 path=R/'plans'/k;path.mkdir(exist_ok=True,parents=True)
 tdata=[]
 for i,sel in enumerate(a):
    old=orig[i];v=x[sel]
    tdata.append(dict(id=i+1,x=int(v[2]),y=int(v[3]),w=int(v[4]),h=int(v[5]),ctu=(int(v[3])//128)*w+int(v[2])//128,
       cell=m[i],mode=int(v[11]),K=int(v[13]),mass=int(v[17]),squares=int(v[18]),last=int(v[12]),lam=v[15],origin=int(v[24]),branch=int(v[25]),
       refOrigin=int(x[old,24]),refBranch=int(x[old,25]),dD=v[29]-x[old,29],dR=v[14]-x[old,14],gain=gain[i],
       lo=v[27]-x[old,28],hi=v[28]-x[old,27],rerank=v[26]-x[reprice[i],26],different=int(pick(sel)!=pick(old)),
       refGain=0))
 origin=x[(x[:,11]==0)&(x[:,24]==-1)];origin=origin[origin[:,0].argsort()]
 for i,q in enumerate(tdata):
    q['refGain']=x[orig[i],26]-origin[i,26]
    assert abs(q['gain']+q['dR']+q['dD']/q['lam'])<1.e-6
    assert q['rerank']>=-1.e-8
 save(path/'selection.csv',tdata)
 (path/'tq4-u1.plan').write_text(s+'\n')
 F=lambda key:sum(u[key]for u in tdata)
 B=int(cat[k]['bits']);fee=24+len(s)
 out=dict(case=k,N=len(z),tree='b'+s,planBits=len(s),fee=fee,total=B,dD=F('dD'),dR=F('dR'),g=F('gain'),lo=F('lo'),hi=F('hi'),switch=F('rerank'),changed=F('different'),applied=int((x[a,11]!=0).sum()),
   search=F('refGain'),pure=100*(F('gain')-fee)/B,combined=100*(F('refGain')+F('gain')-fee)/B)
 print(k,s,'%.5f'%out['pure'],'%.5f'%out['combined'],out['changed'])
 return out
if __name__=='__main__':save(R/'programmable.csv',[decision(k)for k in keys])
