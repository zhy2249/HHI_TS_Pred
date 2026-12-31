from base import *
def budget(fr,qual,period=4):
 x=first=units=0
 for f in np.unique(fr):
  t=0;units+=1
  for k in qual[fr==f]:
   t+=1
   if t>=period and k:x+=1;first+=int(f==0);t=0
 return x,first,units
def one(i):
 t,a=old(i);k=point(i);M,s,ix,p,loc,ok,reg,implicit=scan(t,a)
 e=np.load(cache/f'ep{i}.npy');tu,j,h,m,st,r,u,L,exp,mass=e.T
 pos=np.cumsum(t[:,3]+1)-t[:,3]-1
 if k['cfg']=='LB':
  w=np.load(data/f'width{i}.npz')['width']
  assert np.all(w[:,0]==1)and np.array_equal(L,w[:,1]+w[:,2])
  assert len(t)==len(np.load(data/f'map{i}.npy'))
 keep=(h==0)&implicit[pos[tu]+j];assert np.all(m[keep]>0)
 delta=L[keep]-length(m[keep]-1,r[keep]);assert np.all(delta>=0)
 hits,first,u0=budget(t[:,0],t[:,11]>=5)
 return dict(i=i,cfg=k['cfg'],title=k['title'],qp=k['qp'],tu=len(t),nz=len(a),fr=u0,whole=k['whole_bits'],cap=rate(i,hits),expected=rate(i,hits-u0),first=rate(i,first),later=rate(i,hits-first),hits=hits,zero=int(keep.sum()),overlap=int((delta>0).sum()),delta=int(delta.sum()),lossless=rate(i,delta.sum()),busy=int((t[:,11]>=5).sum()),n0=int((t[:,0]==0).sum()),firstTU=np.mean(t[:,0]==0))
def extra():
 if not(data/'cohort.csv').exists():
  v=P(os.environ['V'])
  cases=read(v/'data/cases.csv');time=read(v/'data/history.csv')
  for a in cases:
   i=int(a['i']);f=np.load(v/f'data/L{i}.npz')
   beg=np.flatnonzero(f['edge']==2)
   u=np.add.reduceat((f['m']>0).astype('i4'),beg)
   np.savez_compressed(data/f'min{i}.npz',obs=np.c_[f['fr'][beg],u].astype('u2'))
   a['t']=min(float(time[i]['cpu0']),float(time[i]['cpu1'])) if i<28 else ''
  write('cohort',cases,data)
 rows=[]
 for r in read(data/'cohort.csv'):
  i=int(r['i']);fr,u=np.load(data/f'min{i}.npz')['obs'].T
  hits,first,fees=budget(fr,u>=5);n=len(fr);b=int(r['bits'])
  rows.append(dict(i=i,case=r['case'],role=r['role'],tu=n,large=int((u>=5).sum()),slots=hits,pct=100*hits/b,first=100*first/b,after=100*(hits-first)/b,us=2e4*float(r['t'])/n if r['t']else''))
 write('cohort',rows)
def mean():
 cfg=groups();sel=read(out/'long.csv');labels={}
 def calc(tag,name,X,field):
  for grp,ii in cfg.items():
   a={int(t['i']):float(t[field])for t in X};y=[a.get(i,0.)for i in ii]
   labels.setdefault(grp,dict(group=grp,n=len(ii)))[tag+name]=np.mean(y)
 for k in ['cap','expected','first','later','lossless','firstTU']:calc('',k,sel,k)
 for row in ['paid','retest','perfect','iid']:
  for tag in ['all','phase1']:
   for w in (8,64,128):
    a=[x for x in read(out/'parity.csv')if x['tag']==tag and int(x['width'])==w]
    calc(tag+str(w),row,a,row)
 for z in ('label','quotient'):
  for v in [0,3]:calc(z,str(v),[a for a in read(out/'limits.csv')if a['scope']==z and int(a['mode'])==v],'cap')
 for j in range(4):calc('paid',str(j),[a for a in read(out/'options.csv')if int(a['partition'])==j],'paid')
 write('long_summary',list(labels.values()))
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:rows=list(ex.map(one,ids()))
 write('long',rows);mean();extra()
