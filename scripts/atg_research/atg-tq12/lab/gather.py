from base import *
import zipfile,shutil,re
def one(i):
 tu,ac=old(i);M,st,own,pos,loc,valid,reg,imp=scan(tu,ac)
 mask=reg&(M>=8);second=np.where(mask)[0];by=np.where(valid&~reg)[0]
 j=np.r_[second,by];u=own[j];p=pos[j]
 base=np.cumsum(tu[:,3]+1)-tu[:,3]-1
 idx=np.full((len(j),5),-1,'i4')
 if len(u):
  for w,h in np.unique(tu[u,1:3],axis=0):
   ix=np.where((tu[u,1]==w)&(tu[u,2]==h))[0];idx[ix]=stencil(w,h)[1][p[ix]]
  slot=tu[u,8]>0;idx[slot]=p[slot,None]+np.arange(1,6)
  live=(idx>=0)&(idx<=tu[u,3,None]);assert np.all(idx[live]>np.repeat(p[:,None],5,axis=1)[live])
  nb=np.r_[M,0][np.where(live,base[u,None]+idx,-1)]
 else:nb=np.empty((0,5),int)
 exp=(nb-(nb>0)).sum(1);mass=nb.sum(1)
 rk=np.where(mask[j],np.searchsorted([12,28,72],exp),np.searchsorted([6,13,27],mass.clip(0,31)))
 gate=(1+st[j]%2)<<rk
 v=np.where(mask[j],(M[j]-8)//2,np.where(M[j]==0,gate,np.where(M[j]<=gate,M[j]-1,M[j])))
 fee=length(v,rk);kind=mask[j].astype(int)
 # Order by TU, then group, pass 2 before bypass, both descending within a group
 sort=np.lexsort((-p,-kind,-(p//16),u))
 y=np.column_stack([u,p,kind,M[j],st[j],rk,v,fee,exp,mass])[sort]
 np.save(cache/f'ep{i}.npy',y)
 q=point(i)
 return dict(i=i,role=q['role'],case=q['case'],bits=q['whole_bits'],tu=len(tu),nz=len(ac),regular=int(reg.sum()),sites=int(valid.sum()),bypass=len(by),high=len(second),rice2=rate(i,fee[kind==1].sum()),overflow=rate(i,fee[kind==0].sum()),parity=rate(i,len(second)),first=rate(i,len(j)),K0=int((rk==0).sum()),maxv=int(v.max(initial=0)))
if __name__=='__main__':
 Z=P(os.environ["Z"]);V=P(os.environ["V"]);U=P(os.environ["U"])
 paths={Z:'7ad007577e1d75e0184c6cbc743ff7f347153c336c10f0be178be814e36a16a3',V:'0df6f46cdfff462d4d6a9cda039b4e679e4b944ca39dd7d38e58673f53585efe'}
 for d,h in paths.items():assert sha(next(d.glob('*materials.zip')))==h
 with zipfile.ZipFile(Z/'TQ10-materials.zip')as z:
  assert z.read('TQ10/data/cases.csv')==(Z/'data/cases.csv').read_bytes()
  shutil.copy(Z/'data/cases.csv',data/'inputs.csv')
  for i in ids():
   f=Z/'data'/f'v{i}.npz';assert z.read('TQ10/data/'+f.name)==f.read_bytes()
   a=np.load(f);np.savez_compressed(data/f'q{i}.npz',tu=a['tu'],ac=a['ac'])
 with ProcessPoolExecutor(3)as ex:rows=list(ex.map(one,ids()))
 write('exposure',rows)
