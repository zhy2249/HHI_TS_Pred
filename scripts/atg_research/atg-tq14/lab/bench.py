from robust import *
import sys
def metrics(i):
 tabs=np.load(data/'banks.npz')
 y=[]
 for tag in ['N','Jscalar','R','Rscalar','Rshort','Rsmall','M','U','old']:
  t=tabs[tag];g=fixed(i,t)
  y.append(dict(i=i,tag=tag,**g))
 return y
def trial(i):
 choices=np.load(data/'banks.npz')
 z=[];ex=[]
 for pv in ['old','iso','fixed']:
  b=Batch(i,price=pv);old=get(b,'best');m,s,y,r=old
  for tag in ['J','N','R','Rscalar','Jscalar','Rshort','Rsmall','M','U','old','base']:
   if pv!='old'and tag not in ['J','N','R','base']:continue
   bank=choices[tag] if tag!='base'else empty
   variants=[(4,0,0.)]
   if pv=='old'and tag in ['J','R','N','base']:
    variants+=[(4,f,0.) for f in [1,2,3,4,5]]+[(16,0,0.),(16,1,0.),(16,2,0.),(1024,0,0.),(4,0,.1),(4,0,.5)]
   if tag=='base':variants=[(4,0,0.),(16,0,0.),(1024,0,0.)]if pv=='old'else variants
   vals={}
   for width,restr,toll in variants:
    w=wide(b,old,bank,width,restr,toll)
    q=compare(b,old,w,bank);vals[width,restr,toll]=q['gain']
    if tag=='base':assert abs(q['gain'])<1e-7,(q['gain'],i)
    k,M,S=w
    a=(m==0)&(M>0);l=(m>0)&(M==0)
    ix=np.flatnonzero(b.j%4==0);ref=b.e-b.l
    hits=np.minimum.reduceat((m==M).astype('i8'),ix)==0
    n0=np.add.reduceat((m!=0).astype(int),ix);n1=np.add.reduceat((M>0).astype(int),ix)
    gate=(n0!=n1)&hits
    # candidate-level measurements, not accumulated gains
    cg=np.flatnonzero(b.j%16==0)
    cgdiff=(np.maximum.reduceat(m,cg)>0)!=(np.maximum.reduceat(M,cg)>0)
    z.append(dict(i=i,tag=tag,price=pv,width=width,lock=restr,toll=toll,changedPackets=int(hits.sum()),KPackets=int(gate.sum()),insert=int(a.sum()),erase=int(l.sum()),nonzeroAdj=int(sum((m>0)&(M>0)&(m!=M))),cgFlip=int(cgdiff.sum()),op=int(k[:,2].sum()),**q))
    if width==4 and pv=='old'and restr==0 and not toll and tag in ['R','J']:
     q0=joint(b,old,bank,trace=True)
     assert np.allclose(w[0],q0[0],atol=1e-7)
     for names,ix1 in [('K',np.flatnonzero(gate)),('move',np.flatnonzero((np.maximum.reduceat(a,ix)>0)&(np.maximum.reduceat(l,ix)>0))),('adjust',np.flatnonzero(np.maximum.reduceat((m>0)&(M>0)&(m!=M),ix)))]:
      for pkt in ix1[:5]:
       k1=ix[pkt];eid=b.u[k1];end=min(k1+4,b.e[eid]+1);arr=lambda a0:'.'.join(map(str,a0[k1:end][::-1]))
       ex.append(dict(i=i,tag=tag,kind=names,tu=int(eid),base=int(b.j[k1]),entry=s[end-1],exit=(s[k1]%2)*2+((s[k1]//2)^(m[k1]%2)),prior=arr(m),next=arr(M),priorSt=arr(s),nextSt=arr(S)))
   if (4,5,0.)in vals:
    get0=lambda w=4,k=0:vals[(w,k,0.)]
    for sub in [[get0(4,5),get0(4,1),get0(4,2),get0(),get0(16),get0(1024)],[get0(4,5),get0(4,4),get0(4,3),get0()]]:
     assert np.min(np.diff(sub))>-1e-7,(i,tag,sub)
 return z,ex
if __name__=='__main__':
 ii=list(range(32))
 with ProcessPoolExecutor(3)as pool:raw=list(pool.map(trial,ii))
 z=sum([q[0]for q in raw],[]);write('sweep',z);write('examples',sum([q[1]for q in raw],[]))
 y=average(z,'mean',['tag','price','width','lock','toll'],['gain','R','D','fixed','reselect','front','other','win','loss'])
 with ProcessPoolExecutor(3)as pool:rep=sum(pool.map(metrics,ids()),[])
 write('realword',rep);a=average(rep,'actual',['tag'],['local0','post','first','unit','coupled'])
 for q in y:
  if q['price']=='old'and q['lock']==0 and q['width']==4 and q['toll']==0 and q['split']in ('Q4','Q2','LB8','LB21','RA5','L26')and q['tag']in ('J','N','R','Jscalar','Rscalar'):
   print(q['split'],q['tag'],np.round([q[k]for k in ['gain','fixed','reselect']],6),flush=True)
