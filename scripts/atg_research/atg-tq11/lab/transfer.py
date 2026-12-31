from selection import *
from evaluate import base,estimate_row,TYPES
def fit_control(typ):
 active=choose(typ,'narrow');other=ids('select','eval');rows=[]
 for i in other:
  f,y,r=bank(i,typ,cached=i<20);n=sorted(active.intersection(f))
  ix=np.random.default_rng(401+i).choice(len(y),min(len(y),45000),replace=False)
  rows.append((np.stack([f[t][ix]for t in n]),y[ix],r[ix]))
 X,Y,R=[np.ascontiguousarray(np.concatenate(k,axis=-1))for k in zip(*rows)]
 nt,dep=12,7;reg=5;u=np.empty((nt,dep,2),'i4');v=np.empty((nt,128),'i4')
 lib.generate(len(Y),len(X),64,nt,dep,.5,reg,*[a.ctypes.data for a in (X,Y,R,u,v)])
 t=[dict(tests=[[n[k],int(s)]for k,s in row],d=v[j].astype(int).tolist())for j,row in enumerate(u)]
 (data/f'cross{typ}.json').write_text(json.dumps(t,separators=(',',':'))+'\n')
def validate(job):
 from evaluate import predict_serial,models
 i,typ=job;f,y,r=bank(i,typ,cached=True);B=int(source()[i]['bits']);tag='cross'if i<12 else 'pnarrow'
 scores0=[]
 for name in ['R2','R4','R6']:
  nr=models[name][TYPES.index(typ)]
  z=predict_serial(f,r,typ,nr,tag)
  scores0.append(dict(i=i,model=name,head=typ,gain=float((base(r,y,typ)-base(z,y,typ)).sum())*100/B))
 return scores0
if __name__=='__main__':
 from evaluate import models
 with ProcessPoolExecutor(3)as ex:list(ex.map(fit_control,TYPES))
 with ProcessPoolExecutor(4)as ex:r=sum(ex.map(validate,it.product(range(12),TYPES)),[])
 pts=read(out/'points.csv');T=[]
 for q in pts:
  i=int(q['i']);m=q['model']
  if i>=28 or m not in ['R2','R4','R6']:continue
  y={s:float(q[s])for s in TYPES} if i>=12 else {v['head']:v['gain']for v in r if v['model']==m and v['i']==i}
  price=sum(y.values());T.append(dict(i=i,model=m,held=q['title'],train='four'if i<12 else 'three',gain=price,paid=price-2400/int(q['bits']),**y))
 write('cross',T)
 for m in ['R2','R4','R6']:
  for k,ii in [('A',range(12)),('B',range(12,28)),('all',range(28))]:
   t=[q for q in T if q['model']==m and q['i']in ii];print(k,m,np.round([np.mean([x[v]for x in t])for v in ['gain','paid',*TYPES]],5))
