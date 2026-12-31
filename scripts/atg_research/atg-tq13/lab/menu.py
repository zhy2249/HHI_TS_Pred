from relay import *
def menus(b,tag,k,kind=0):
 cond=gate(b,k);t=tags(b,tag);cnt=t.max()+1
 v=np.full((b.n,cnt,5),-1e7)
 # if action=0, only original center, zero fee, else raw enable bit plus a tag-specific alternative
 for z in range(5):
  ok=(b.F<=0) | (cond & (b.F==z))
  g=b.g-(cond & (z!=0)).astype(int)
  np.maximum.at(v[:,:,z],(b.id[ok],t[ok]),g[ok])
 return v*100/bits(b.i)
def verify(b,tag,k,actions):
 m=actions[tags(b,tag)];on=(m>0)&gate(b,k)
 ok=(b.F<=0)|(on&(b.F==m))
 cost,w=b.choose(np.where(ok,on.astype(int),1e20))
 z,q=b.choose(np.where(b.F<=0,0,1e20))
 assert np.allclose(z,b.base)
 fresh=b.F[w]>0;oldFree=b.max(np.where((b.F<=0)&(~on),b.g,-1e20))
 oldGate=b.max(np.where((b.F<=0),b.g-on.astype(int),-1e20))
 gain=b.base-cost
 assert np.max(abs(b.R[q]-b.R[w]+b.D[q]-b.D[w]-on[w]-gain))<1e-6
 return dict(i=b.i,gain=b.pc(gain),first=b.pc(gain[b.fr[b.j0]==0]),R=b.pc(b.R[q]-b.R[w]),D=b.pc(b.D[q]-b.D[w]),debit=b.pc(on[w]),on=int(np.sum(on[w])),fresh=int(fresh.sum()),away=b.pc(gain[~fresh]),sumloss=b.pc(gain.clip(max=0)),sumpaid=b.pc(oldGate),tuned=b.pc(gain-oldGate),fallback=int(np.sum(on[q]&(~on[w]))),activated=int(np.sum(~on[q]&on[w])),modechange=int(np.sum(m[q]!=m[w])))
def search0(tag):
 r=[]
 folds=[[0,1],[2,3],[0,2],[1,3],[0,1,2,3]]
 for k in (0,1,2,3,4,5):
  a=[menus(bank(i),tag,k)for i in range(4)]
  for fold in folds:
   S=Search(np.concatenate([a[i]for i in fold])/len(fold))
   p=S.solve()
   for i in range(4):
    b=bank(i);d=verify(b,tag,k,p)
    assert abs(d['gain']-np.sum(np.take_along_axis(a[i],p[None,:,None],2).max(1)))<1e-7
    r.append(dict(tag=tag,gate=k,fold=''.join(map(str,fold)),inside=int(i in fold),rule=''.join(map(str,p)),joint=S.amb,optimum=S.best,ideal=S.free,constant=S.uniform,**d))
 return r
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(search0,['S','O','C','T','K','M','P','H']))
 write('menu',sum(r,[]))
 for u in r:
  print(u[0]['tag'],np.array([[np.mean([x['gain']for x in u if x['gate']==k and x['fold']in obs and x['inside']==inside])for k in range(6)]for obs,inside in [(['0123'],1),(['01','23'],0),(['02','13'],0)]]).round(4),flush=True)
