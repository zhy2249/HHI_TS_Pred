from gscore import *
fn=dll.freecost;fn.restype=None;fn.argtypes=[ct.c_int]+[ct.c_void_p]*9+[ct.c_int,ct.c_int,ct.c_double,ct.c_void_p]
def free(b,t,p,k):
 tab=np.zeros(32,'i4').reshape(2,4,4)
 if t in [1,2]:
  tab[:,0,1]=-128
  if t==2:tab[:,1:,:2]=[32,-64]
 if t==3:tab=H([int(t['delta'])for t in read(T/'model.csv')if int(t['mode'])==2])
 out=np.empty((len(b.l),2));xx=H(b.I)
 fn(len(b.l),*ptr(b.l,b.x,b.w,b.d,b.q,b.k,b.occ,xx,tab),t,p,k,*ptr(out))
 return out
def calc(i):
 b=Batch(i);v=[];cost0=b.w*np.add.reduceat(b.x*b.x,b.e-b.l)
 for p,k in [(0,0),(1,.5),(1,1),(1,1.5),(2,.5),(2,1),(2,1.5)]:
  r=free(b,0,p,k)
  for typ,nm in enumerate(['C','A','B','G2']):
   s=free(b,typ,p,k)
   if p==0:
    q=(D0,A,MAIN)[typ] if typ<3 else None
    if q:
     assert np.allclose(b.solve(rate='occ',**q)[:,0],s[:,0]+cost0,atol=1e-7)
    else:
     for cls in range(2):
      m=b.I==cls;assert np.allclose(b.solve(rate='occ',**gconfig(2,cls))[:,0][m],(s[:,0]+cost0)[m],atol=1e-7)
   v.append(dict(i=i,model=nm,policy=p,tax=k,refL=int((r[:,1]!=b.l).sum()),changedL=int((r[:,1]!=s[:,1]).sum()),empty=int((s[:,1]<0).sum()),refempty=int((r[:,1]<0).sum()),gain=b.gain(r,s)))
 return v
if __name__=='__main__':
 with ProcessPoolExecutor(5)as f:z=sum(f.map(calc,range(32)),[])
 write('free',z)
 for grp in [list(range(6)),ids('eval')[:-1],ids('eval')[-1:]]:
  for model in ['A','B','G2']:
   print(grp[0],model,np.round(np.mean([[q['gain']for q in z if q['i']==i and q['model']==model]for i in grp],0),5))
