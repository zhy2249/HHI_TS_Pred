from project26 import *
def closure(U,gmat):
 # group-average Frobenius loss from projecting a diagonal decay back to the retained row space
 P=U@U.T
 a=P.diagonal()@gmat.diagonal()-np.sum(P*P*gmat)
 return max(a,0)/max(1.e-12,P.diagonal()@gmat.diagonal())
def analyze(save=True):
 tr=stats();dv=stats('select')
 batch,c=dataset('train')
 mark=batch['decay'][:,0]!=256
 z=batch['decay'][mark].astype(float)/256
 gmat=(z.T@z)/len(z)
 uniq=np.unique(z,axis=0)
 energy=np.diag(gmat)
 diff=np.maximum(0,energy[:,None]+energy[None,:]-2*gmat)
 masks=[]
 for i in range(16):
  for j in range(i):
   masks.append(dict(left=j,right=i,decayrms=np.sqrt(diff[i,j]),distinguished=sum(uniq[:,i]!=uniq[:,j]),peak=np.max(abs(uniq[:,i]-uniq[:,j])),k=len(uniq)))
 assert min(t['distinguished']for t in masks)>0
 rows=[];models=[];merged=[]
 for layer in [0,1,2]:
  for g in [-1,0,2,3,4,5,6]:
   m=Model(tr,dv,layer,g,4)
   choices=remove(m.R)
   for n in (4,6,8,10,12,14):
    u,v=solve(m.R,n,16)
    for label,W in [('rotate',u@v.T),('axes',choices[n])]:
     if label=='axes':
      U=np.eye(16)[:,np.flatnonzero(np.max(abs(W),axis=1)>0)]
     else:U=u
     error=closure(U,gmat)
     rows.append(dict(id=len(rows),g=g,layer=layer,n=n,kind=label,leak=error,**m.score(W)))
     models.append(W)
  for n in (4,6,8,10,12,14):
   for t in ('rotate','axes'):
    sel=[v for v in rows if v['kind']==t and v['n']==n and v['layer']==layer]
    assert len(sel)==7
    a=sel[0];q=sel[1:]
    merged.append(dict(layer=layer,n=n,kind=t,globalL=a['LB'],globalR=a['RA'],conditionalL=sum(v['LB']for v in q),conditionalR=sum(v['RA']for v in q),costL=sum(v['costLB']for v in q),costR=sum(v['costRA']for v in q),leak=a['leak']))
 if save:
  for k,v in [('distinguish',masks),('choices',rows),('merges',merged)]:save26(k,v)
  with (work26/'region.f64').open('wb')as h:h.write(np.asarray(models,'<f8').tobytes());h.flush();os.fsync(h.fileno())
  print('signatures',len(uniq),min(t['decayrms']for t in masks))
  for v in merged:
   if v['n']in [8,12,14]:print(v['layer'],v['n'],v['kind'],*[round(v[k],4)for k in ('globalL','globalR','conditionalL','conditionalR','costL','costR','leak')])
 return masks,rows,merged
if __name__=='__main__':analyze()
