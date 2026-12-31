from prefix import *
def aux(job):
 i=job['i'];tls=[];ids0=[]
 for f in range(32):
  a,h,src=obtain(job,f);c=a['c'];ph=a['phase'];pl=a['plane']
  xaxis=(((c>=711)&(c<789))|((c>=1125)&(c<1203)))&(ph==6)&(a['axis']==1)&(a['hx']==0)
  yaxis=(ph==6)&(a['axis']==2)&(a['hy']==0)&(a['maxX']==0)
  start=np.flatnonzero((pl==1)&(xaxis|yaxis))
  reg=(pl==1)&(ph==8)&(a['position']>0)
  body=np.flatnonzero(reg&(a['edge']==2)&(a['kind']==1))
  assert len(body)==len(start) and np.all(start<body)and np.all(body[:-1]<start[1:])
  if not len(start):continue
  def within(v):
   v=np.r_[0,np.cumsum(v,dtype='i8')]
   return v[body]-v[start]
  color=(ph==6)&(pl>=2)&(pl<=3)&((a['axis']==1)|(a['axis']==2))&(((c>=711)&(c<789))|((c>=1125)&(c<1203)))
  sx=within(color&(a['axis']==1)&(a['truth']>0));sy=within(color&(a['axis']==2)&(a['truth']>0))
  nx=within(color)
  # Only actual intervening prefix answers before Y body, independent of Y coefficient values
  x=within(color&(pl==2)&(a['truth']>0));y=within(color&(pl==3)&(a['truth']>0))
  cg=(ph==8)&(pl==1)&np.isin(c,[175,176,833,834])
  gi=np.flatnonzero(cg);gid=np.searchsorted(body,gi)-1
  assert not len(gid)or gid.min()>=0
  length=np.maximum(0,a['groupIndex'][body].astype(int)-2)
  assert np.array_equal(np.bincount(gid,minlength=len(body)),length)
  if len(gid):
   assert np.array_equal(a['groupIndex'][gi],(np.cumsum(length)[gid]-np.arange(len(gi)))+1)
  tot=np.bincount(gid,a['truth'][gi],minlength=len(start)).astype(int)
  last=a['groupIndex'][body];assert np.all((last<=1)|(a['position'][body]>16))
  assert np.all((a['group'][gi]==1)&(a['position'][gi]==0))
  tls.append(np.column_stack([sx,sy,x,y,nx,last,tot]))
  ids0.append(a['truth'][gi])
 v=loadL(job['i'],'groupIndex edge');c=np.vstack(tls);u=np.concatenate(ids0)
 assert np.array_equal(v['groupIndex'][v['edge']==2],c[:,5])
 np.savez_compressed(data/f'H{i}.npz',col=c.astype('i2'),mask=u)
 print(i,len(c),sum(c[:,4]>0),len(u),flush=True)
 return dict(i=i,tu=len(c),color=int(sum(c[:,4]>0)),groups=len(u),multiple=int(sum(c[:,5]>2)),active=int(u.sum()))
if __name__=='__main__':
 with cf.ProcessPoolExecutor(4)as ex:write('side',list(ex.map(aux,low)),data)
