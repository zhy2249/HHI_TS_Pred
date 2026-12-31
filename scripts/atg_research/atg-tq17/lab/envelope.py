from reader import *
test=['A','B0','Cg','D0','D','J0','G']
labels=['D0','B0','Cg','DC','DB','cross','D','J0','G']
def row(d):
 v=d[:,:5].astype(float);v[:,1:]+=v[:,0:1]
 return v
def run(i):
 R=[];fb,ip=frameinfo(i)
 for b in [0,1]:
  for a,tab,legal,d,old,new in files(i,b):
   n=len(a);choice0=a[:,-1]
   low=np.full((n,len(labels),5),1e13);hi=-low.copy();nom=hi.copy()
   for ti,ts in enumerate(tab):
    ix=np.flatnonzero(legal[:,ti])
    if not len(ix):continue
    z0={k:old[k][ix]for k in np.unique(ts)};v0={k:r[ix]for k,r in new.items()}
    x=records(a[ix],d[ix],tab,z0,v0,b,ts,False)
    p=records(a[ix],d[ix],tab,z0,v0,b,ts,True);g=trim(x,p,b,'active')
    w={}
    for tag in test:
     geo,m,ty=profiles[tag];u={'old':x,'rp':p,'active':g}[geo]
     w[tag]=row(pick0(u,award(u,b,m,ty)))
    v=[w['A']-w[t]for t in ['D0','B0','Cg']]+[w['Cg']-w['D0'],w['B0']-w['D0'],w['Cg']-w['D0']-w['A']+w['B0']]+[w['A']-w[t]for t in ['D','J0','G']]
    v=np.stack(v,1)
    low[ix]=np.minimum(low[ix],v);hi[ix]=np.maximum(hi[ix],v)
    u=choice0[ix]==ti;nom[ix[u]]=v[u]
   assert np.all(low<=nom+1e-7)and np.all(nom<=hi+1e-7)
   R.append((low,nom,hi,a[:,0],legal.sum(1)))
 L,N,H,fr,c=map(np.concatenate,zip(*R))
 a=[]
 for key,t,den in [('window',fr>=0,fb.sum()),('I',ip[fr],fb[ip].sum()),('B',~ip[fr],fb[~ip].sum()),('first',fr==0,fb[0])]:
  for k,name in enumerate(labels):
   z={head+suffix:100*v[t,k,j].sum()/den for head,v in [('low',L),('mid',N),('high',H)]for j,suffix in enumerate(['','Local','Post','Alt','Last'])if suffix!='Last' or i<23}
   if i>=23:
    for part in ['low','mid','high']:z[part+'Last']=''
   a.append(dict(i=i,case=rows[i]['case'],scope=key,tag=name,total=int(sum(t)),ambiguous=int(sum(t&(c>1))),**z))
 return a
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:z=sum(ex.map(run,ids()),[])
 write('bounds',z)
 r=average(z,'bounds_mean',['scope','tag'],[k for k in list(z[0])[4:]if 'Last'not in k])
 for t in r:
  if t['tag']in ['B0','D0','DC','cross']and t['split']in ['eval','L26']and t['scope']in ['window','I']:print(t['split'],t['scope'],t['tag'],np.round([t[k]for k in ['low','mid','high','lowLocal','midLocal','lowPost','midPost','highPost']],5))
