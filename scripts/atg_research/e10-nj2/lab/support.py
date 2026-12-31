from dev import *
def rollout():
 src=['K06','K10']
 ids=sorted(set(u[0]for label in src for u in unitlist(label)))
 a=cc.defaultdict(lambda:np.zeros((len(ids),3,64),dtype=np.int64));ix=pos[1][ids]
 for r in get('bvi')+get('capture'):
  st='bvi'if r['role']in ('screen','bvi_check')else r['role'];cfg=r['cfg']
  x=np.memmap(zpath(r['case']),mode='r',dtype=wire)
  for j in range(0,len(x),32768):
   v=x[j:j+32768];c=v['code']&2047;take=c>=10
   y=c[take];g=np.searchsorted([16,21],y,side='right').astype('i4')
   adr=v['adr'][take][:,ix]
   for u in range(len(ids)):
    h=adr[:,u]
    counts=np.bincount(np.where(h==255,192,h+64*g),minlength=193)
    a[st,cfg][u]+=counts[:192].reshape(3,64)
  del x;cold(zpath(r['case']))
 rows0=[]
 for tag in src:
  for (w,c),num in a.items():
   post=trial=same=opposite=alluse=0
   for j,(ii,v,step,zero,z)in enumerate(unitlist(tag)):
    xx=num[ids.index(ii)]
    obs=np.where(np.array(v)[:,None]!=0,xx,0)
    st=np.array(z)!=zero
    pos1=np.sum(np.where(np.array(v)[:,None]>0,xx,0),axis=0)
    neg1=np.sum(np.where(np.array(v)[:,None]<0,xx,0),axis=0)
    dual=(pos1>0)&(neg1>0)&st
    shared=((obs>0).sum(0)>1)&st
    post+=int(dual.sum());trial+=int((((obs.sum(0))>0)&st).sum())
    same+=int(shared.sum());opposite+=int(obs[:,dual].sum());alluse+=int(obs[:,st].sum())
   rows0.append(dict(dictionary=tag,window=w,cfg=c,active_cells=trial,shared_cells=same,opposite_cells=post,active_reads=alluse,opposite_reads=opposite,opposite_pct=100*opposite/alluse))
 write(tables/'support.csv',rows0)
 print(len(rows0),[(h['dictionary'],h['cfg'],round(h['opposite_pct'],1))for h in rows0 if h['window']=='main'])
if __name__=='__main__':rollout()
