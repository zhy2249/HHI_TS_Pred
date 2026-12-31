from robust import *
def run(i):
 t=np.load(data/'training.npz')['moments'];ii=list(range(4))+ids('learn')
 # exclude all historical Q and L intervals of this title; keep equal Q and L source totals.
 fold=[k for k,j in enumerate(ii) if row(j)['title']!=row(i)['title']]
 a=t[[v for v in fold if v<4]].mean(0)
 c=t[[v for v in fold if v>=4]].mean(0)
 u=np.array([a]*4+[c]);b=Batch(i);old=get(b,'best')
 r=[]
 for label,v in [('R',robust(u)),('Rscalar',robust(u,'axis')),('J',kernel((a[0]+c[0])/2)),('N',kernel((a[0]+c[0])/2)*(group()[0]>0))]:
  assert all(row(ii[j])['title']!=row(i)['title']for j in fold)
  h=wide(b,old,H(v),4)
  x=compare(b,old,h,v)
  has=i>=6 and label!='J';z=fixed(i,v)if has else {}
  r.append(dict(i=i,tag=label,title=row(i)['title'],used=len(fold),gain=x['gain'],fixed=x['fixed'],extra=x['reselect'],local0=z.get('local0',''),post=z.get('post','')))
 return r
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=sum(ex.map(run,range(32)),[])
 write('cross',r)
 for k,v in split().items():
  if k not in ('Q6','LB8','LB21','RA5','L26'):continue
  for tag in ('R','J','N','Rscalar'):
   z=[t for t in r if t['tag']==tag and t['i']in v]
   print(k,tag,np.mean([[a[j]for j in ['gain','extra']+([]if tag=='J'or v[0]<6 else ['local0','post'])]for a in z],0).round(6))
