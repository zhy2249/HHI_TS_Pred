from repair import *
from score import combine
# Reuse one-detour labels only near a promising MTS projection. This gate is ENCODER ONLY.
def item(i):
 out1=[]
 for b in [0,1]:
  a,z,p,m,n=zstore(i,b)
  limit=16 if b else 7
  na=len(z);bidx=[0,5] if b else [3];slots=6 if b else 4
  ordinary=z.copy();ordinary[:,:,0]+=np.where(m,0.,big)
  ref=pick0(ordinary,np.zeros(m.shape))
  lb=ordinary[:,4:,0].reshape(na,slots,16).min(2)
  g=ordinary[:,4:,0].reshape(na,slots,16).argmin(2)
  K=ordinary[:,4:,6].reshape(na,slots,16)[np.arange(na)[:,None],np.arange(slots),g]
  prog=lb-ref[:,0,None]
  N=a[:,1].astype('i8')*a[:,2];size=N.sum()*(slots+1);fb,I=frameinfo(i)
  for kind in ['B0','D0']:
   for tag,T,eps in [('winner',0,0),('near2',2,0),('loose',4,2),('broad',8,4),('open',1e9,1024)]:
    go=(prog<=T+1.e-5)&(K>=limit-eps)
    if tag=='open':go=np.ones_like(go,bool)
    # Always allow the four unrepaired survivor traces of the original modes.
    use=m.copy();use[:,4:]|=np.repeat(go,16,1)
    orig=z.copy();orig[:,:,0]+=np.where(use,0.,big)
    path=orig;extra=np.zeros(na,'i4');rerun=go.sum(1)
    if kind=='D0':
     # Altered geometry is never silently undone. A missing new candidate simply cannot be chosen.
     alt=p.copy()
     for t,s in [(0,1),(5,2)]if b else [(3,1)]:
      c=go[:,t]
      extra+=c;alt[:,4+t*16+s:4+(t+1)*16:4,0]+=np.where(c[:,None],0.,big)
     path=trim(orig,alt,b,'active')
    v=award(path,b,'2','plain');win=pick0(path,v)
    control=pick0(orig,np.zeros(orig.shape[:2]));debit=delta(ref,control);d=delta(control,win);Iflag=I[a[:,0]]
    out1.append(dict(i=i,b=b,name=kind,tag=tag,poolGap=pct(i,debit[:,0].sum()),tu=na,base=(slots+1)*na,pixbase=size,extra=extra.sum(),nonzero=rerun.sum(),extraPix=N@extra,repairPix=N@rerun,raw=pct(i,d[:,0].sum()),local=pct(i,d[:,1].sum()),post=pct(i,d[:,2].sum()),alt=pct(i,d[:,3].sum()),Is=100*d[Iflag,0].sum()/fb[I].sum(),Bs=100*d[~Iflag,0].sum()/fb[~I].sum()))
 return out1
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:z=sum(ex.map(item,ids()),[])
 z=combine(z,['name','tag'],4)
 for t in z:
  t['extraShare']=100*t['extraPix']/t['pixbase']
  t['passShare']=100*t['repairPix']/t['pixbase']
 for t in z:
  if t['tag']=='open':
   u=next(c for c in read(out/'splice.csv')if int(c['i'])==t['i']and c['solver']=='one' and c['tag']==t['name']+'-A')
   assert np.isclose(float(u['raw']),t['raw'])
 write('gate',z);y=average(z,'gate_mean',['name','tag'],list(z[0])[4:])
 for v in y:
  if v['split']in ['L26','eval']:print(v['split'],v['name'],v['tag'],np.round([v[k]for k in ['raw','local','post','alt','extraShare','passShare']],5))
