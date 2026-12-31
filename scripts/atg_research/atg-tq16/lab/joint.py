from conditional import *
# candidate masks (which original slot, which DQ exit, which learned geometry)
spec={
 'I0':[(0,1,0)],'I5':[(5,2,5)],'I1':[(1,3,1)],'I05':[(0,1,0),(5,2,5)],'I015':[(0,1,0),(1,3,1),(5,2,5)],
 'I6':[(t,(t+1)%4,t)for t in range(6)],'I15':[(1,3,1),(5,2,5)],
 'Icheap':[(0,1,0),(1,3,0),(4,0,0),(5,2,0)],'Icheap5':[(0,1,5),(1,3,5),(4,0,5),(5,2,5)],
 'I4':[(t,t, t)for t in range(4)],'I45':[(4,2,4),(5,2,5)],
 'Iall':[(t,s,t)for t in range(6)for s in range(4)]}
cols=['raw','local','post','alt','endpoint','rate','D','tax']
def exact(i,names,tag='cold10_5',diagnostic=False):
 r=baseline(i,1);pos=0
 alternative=bank(i,1,tag)
 z=[];deluxe=[]
 for s,tab,univ in rawtable(i,1):
  a,X,_,_,_,_,_,_,pair,j=s;n,h,w=X.shape;sl=slice(pos,pos+n);pos+=n
  t=a[:,7]-5;good=(t[:,None]<0)|(tab[:,t].T==pair[:,None])
  matched=r['meta'][sl,17].astype(int)
  d=r['d'][sl].copy()
  alt=alternative[sl];mix={}
  for name in names:
   for u,v,alt0 in spec[name]:
    ix=(u,v,alt0)
    if ix in mix:continue
    if u==alt0:mix[ix]=alt[:,u,v]
    else:
     # An alternative atom may inhabit a different slot. Reprice its feasible suffix there.
     B=get(tag);v0=feature(s,operands(h,w,B,alt0,1))
     mix[ix]=vectors(v0,chargeflag(a,v0,1,u),u)[:,v]
  zhigh=np.full((n,len(names),8),-1.e20);zlow=-zhigh;zmid=zlow*0
  stats=np.zeros((n,len(names),5));stored={}
  for ti,st in enumerate(tab):
   ix=np.flatnonzero(good[:,ti])
   if not len(ix):continue
   vlist=[]
   for jj,b0 in enumerate(st):
    if (jj,b0)not in stored:
     x=univ[b0].astype(float);stored[jj,b0]=vectors(x,chargeflag(a,x,1,jj),jj)
    vlist.append(stored[jj,b0][ix])
   oldset=np.concatenate(vlist+[d[ix,None]],axis=1)
   cost=oldset[:,:,0];old=pick(oldset)
   index=cost.argmin(1);use=matched[ix]==ti
   if use.any():assert np.allclose(old[use,0],r['guess'][sl][ix[use],0],atol=1.e-4)
   for num,name in enumerate(names):
    options=spec[name];removed=[u*4+v for u,v,b in options]
    lost=np.isin(index,removed);ref=old.copy()
    if lost.any():ref[lost]=pick(np.delete(oldset[lost],removed,axis=1))
    extra=pick(np.stack([mix[k][ix]for k in options],1))
    chosen=select(ref,extra);adv=(old-chosen)[:,[0,1,2,4,5,6,7,8]]
    zhigh[ix,num]=np.maximum(zhigh[ix,num],adv)
    zlow[ix,num]=np.minimum(zlow[ix,num],adv)
    who=ix[use];zmid[who,num]=adv[use]
    stats[who,num]=np.c_[np.maximum(0,old[:,0]-extra[:,0]),np.maximum(0,chosen[:,0]-old[:,0]),lost,extra[:,0]<ref[:,0],a[ix,0]==0][use]
  assert (zlow<=zmid+1e-6).all()and(zhigh>=zmid-1e-6).all()
  if 'Iall'in names:
   t=names.index('Iall')
   D=select(d,pick(alt))
   assert np.allclose(r['best'][sl,0]-D[:,0],zlow[:,t,0],atol=.0002)
   assert np.allclose(r['bad'][sl,0]-D[:,0],zhigh[:,t,0],atol=.0002)
  z.append((a,zlow,zmid,zhigh,stats))
 A,L,C,H,T=map(np.concatenate,zip(*z))
 for k,name in enumerate(names):
  g,h,lost,won,fr=T[:,k,:].T
  assert np.allclose(g-h,C[:,k,0])
  pc=lambda x:pct(i,x.sum())
  dic=dict(i=i,case=rows[i]['case'],rule=name,**{pre+u:pc(d[:,k,j])for pre,d in [('lo_',L),('',C),('hi_',H)]for j,u in enumerate(cols)},added=pc(g),regret=pc(h),displaced=int(lost.sum()),used=int(won.sum()),first=pc(C[:,k,0]*fr),action=len(set(v[2]for v in spec[name])))
  deluxe.append(dic)
 return deluxe
def run_i(i):return exact(i,list(spec))
def eval_i(all1):
 ii=ids() if all1 else ids('learn')+ids('select')
 with ProcessPoolExecutor(6)as ex:z=sum(ex.map(run_i,ii),[])
 write('intra',z);r=average(z,'intra_mean',['rule'],list(z[0])[3:])
 for g in (['eval','L26']if all1 else ['learn','select']):
  for t in r:
   if t['split']==g:print(g,t['rule'],np.round([t[k]for k in ['lo_raw','raw','hi_raw','local','post','alt','added','regret']],5))
if __name__=='__main__':eval_i('all'in sys.argv)
