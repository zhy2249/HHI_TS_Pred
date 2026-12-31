"""Frozen variants. Matched nominal choices, alternate pricing and projection. No new training."""
from joint import *
def rp(i,b):
 r=baseline(i,b);meta=r['meta'];n=len(meta)
 alt=bank(i,b,'cold10_5'if b else'graph0_3')
 # orientation witness for sensitivity. Not observable at all points, never used by the decoder.
 if b:
  blocks=[];pos=0
  for s,tab,U in rawtable(i,1):
   a=s[0];h=len(a);gi=meta[pos:pos+h,17].astype(int);pos+=h
   mat=np.zeros((h,6,4,11))
   for t in range(6):
    values=tab[gi,t]
    for k in np.unique(values):
     z=U[k].astype(float);m=values==k;mat[m,t]=vectors(z[m],chargeflag(a[m],z[m],1,t),t)
   blocks.append(mat)
  B=np.concatenate(blocks);replaced=[(0,1),(5,2)]
 else:B=r['bank'];replaced=[(3,1)]
 orig=np.concatenate([r['d'][:,None],B.reshape(n,-1,11)],1)
 remove=[1+4*t+c for t,c in replaced]
 keep=np.delete(orig,remove,axis=1)
 new=alt[:,[t for t,c in replaced],[c for t,c in replaced]]
 assert np.allclose(pick(orig)[:,0],r['guess'][:,0],atol=1.e-4)
 return orig,keep,new,meta
def point(i):
 parts=[];work0=[];ex=[]
 for b in [0,1]:
  orig,keep,new,m=rp(i,b)
  h=m[:,2];w=m[:,1];l=h*w;newn=new.shape[1];cost=(5+2*b)*l
  old=pick(orig);fallback=pick(keep);choose=select(fallback,pick(new))
  o=old[:,0];v=fallback[:,0];p=choose[:,0]
  tag=np.maximum(0,v-p)
  backup=(v>o+1e-7)
  used=tag>1e-7
  assert np.allclose(np.minimum(v,p),p)
  work0.append(np.c_[l,cost,tag,v-o,np.full(len(m),newn),used,backup,old[:,10],choose[:,10]])
  for k in [0,1,2,4,5]:
   if k==5 and i>=23:continue
   u=orig[:,:,k].min(1);z=keep[:,:,k].min(1);t=new[:,:,k].min(1)
   parts.append((k,np.sum(u-np.minimum(z,t)),np.sum(old[:,k]-choose[:,k]),np.sum(u-z)))
  for k in [0.85,1.15]:
   f=lambda x:x[:,:,7]+k*x[:,:,6]
   u=f(orig).min(1);z=f(keep).min(1);t=f(new).min(1)
   parts.append((int(100*k+.5),np.sum(u-np.minimum(z,t)),np.sum(old[:,7]-choose[:,7]+k*(old[:,6]-choose[:,6])),np.sum(u-z)))
  for k in [0,1]:
   I=np.where(used & ((o-p>1.e-5)if k==0 else(o-p< -1.e-5)))[0]
   if k:I=np.where(o-p< -1.e-5)[0]
   if not len(I):continue
   u=I[0]
   ex.append(dict(i=i,region=b,sign=k,uid=int(m[u,8]),fr=int(m[u,0]),w=int(w[u]),h=int(h[u]),oldslot=int(old[u,-1]),oldstate=int(old[u,-2]),slot=int(choose[u,-1]),state=int(choose[u,-2]),Jold=o[u],Jdrop=v[u],Jnew=p[u],deltaD=old[u,7]-choose[u,7],deltaR=old[u,6]-choose[u,6],saving=o[u]-p[u]))
 names={0:'raw',1:'local',2:'post',4:'alt',5:'header',85:'scale85',115:'scale115'}
 table=[]
 for k,name in names.items():
  val=[p[1:]for p in parts if p[0]==k]
  if not val:continue
  a,b,c=pct(i,np.sum(val,axis=0))
  table.append(dict(i=i,score=name,paired=a,frozen=b,fallback=c))
 C=np.concatenate(work0);l,cost,tag,reg,n,used,forced,oldSlot,newSlot=C.T
 # extra candidate pixels needed under exhaustive original menu for these selected cases only
 p=lambda x:pct(i,float(np.sum(x)))
 res=dict(i=i,case=rows[i]['case'],N=len(l),added=int(n.sum()),oldMAC=int(cost.sum()),extra=int(l@n),extraFraction=(n@l)/cost.sum(),displaced=int(sum(forced)),used=int(sum(used)),switch=int(sum(oldSlot!=newSlot)),required=p(reg),penaltyBits=np.sum(tag-reg)/max(sum(used),1))
 hist=next((t for t in read(data/'history.csv')if t['base']==rows[i]['stream_sha']),None)
 if hist:
  sec=(float(hist['cpu0'])+float(hist['cpu1']))*.5
  res.update(oldDec=sec,ms=.02*sec*1000,nsEligible=.02*sec*1e9/len(l))
 else:res.update(oldDec='',ms='',nsEligible='')
 # Even a clairvoyant extra-forward test scheduler must pay the displacement cost. Each useful new path costs at least one whole candidate.
 order=np.argsort(-tag/l);g=tag[order];n1=l[order];h=np.cumsum(n1)-n1
 for pct0 in [0,1,2,5,10,20]:
  u=g@np.clip((cost.sum()*.01*pct0-h)/n1,0.,1.)
  res['ceiling'+str(pct0)]=p(u)-p(reg)
 res['all']=p(tag-reg)
 y=next(t for t in read(out/'comparison.csv')if int(t['i'])==i and t['variant']=='RP')
 assert abs(res['all']-float(y['scenario']))<2e-6
 return table,res,ex
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:r=list(ex.map(point,ids()))
 z=sum([v[0]for v in r],[]);write('stress',z)
 x=average([t for t in z if t['score']!='header'],'stress_mean',['score'],['paired','frozen','fallback'])
 write('work',[v[1]for v in r]);write('example',sum([v[2]for v in r],[]))
 for t in x:
  if t['split']in ['eval','L26']:print(t['split'],t['score'],np.round([t['paired'],t['frozen'],t['fallback']],5))
