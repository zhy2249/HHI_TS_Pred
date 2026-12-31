from twentyseven import *
import numpy as np
def reachable(save=True):
 x=(work24/'Joint24.bin').read_bytes();assert sha(work24/'Joint24.bin')==tab24('cards')[-1]['digest']
 a=np.frombuffer(x[6400:9248],'<u2');slot=a&511
 assert len(set(a))==len(set(slot))==384 and max(slot)==383
 gt=set();single=set();sig=set();late=set();allc=set()
 for t0 in tab27('ctxt'):
  v=int(t0['offset']);ix=set(range(v,v+int(t0['rows'])))
  assert not ix&allc;allc|=ix
  if int(t0['last'])<7:single|=ix
  else:late|=ix
  if t0['type']=='sig':sig|=ix
  else:gt|=ix
 def region(*pairs):return set().union(*(set(range(i,j))for i,j in pairs))
 assert gt==region((269,445),(535,711),(927,1103)) and sig==region((179,269),(445,535),(837,927))
 assert len(single)==666 and len(late)==132
 used0=set(slot[list(single)]);paired=set(slot[list(set(range(1424))-single)])
 missing=sorted(set(range(384))-paired);assert len(missing)==60
 w=np.frombuffer(x[12704:18848],'u1').reshape(768,8);g=np.frombuffer(x[12320:12704],'u1');table=np.column_stack([w,np.column_stack([g&15,g>>4]).ravel()])
 active=[i for i in range(768)if i%2==0 or i//2 not in missing]
 r=[i for i in range(768)if i not in active]
 rows=[];agg=[];out=[]
 for part in ('train','select'):
  traces=tab27(part+'_use');summary=tab27(part+'_mark')
  src={v['i']:v for v in tab26(part+'_sample')}
  assert len(src)==len(summary)and all(all(z[k]==src[z['i']][a]for k,a in [('digest','digest'),('writes','ends'),('active','active'),('n','n')])for z in summary)
  byid=by([z for z in traces if z['method']=='0'],lambda v:int(v['id']))
  bytask=by([z for z in traces if z['method']=='1'],lambda v:int(v['id']))
  assert set(bytask)==set(range(49))-{37,38}
  for task in (31,13,14,15):assert all(int(v['one'])==0 and int(v['pair'])==0 for v in bytask[task])
  assert len(byid)==384
  for ix,values in sorted(byid.items()):
   counts={k:sum(int(z[k])for z in values)for k in ('n','end','pair','zero','one')}
   assert (ix in missing)==(counts['pair']==0)==(counts['one']==0)
   rows.append(dict(part=part,id=ix,number=np.sum(slot==ix),restricted=ix in missing,mixed=ix in used0 and ix in paired,**counts))
  for cfg in ('LB','RA'):
   b=[v for v in summary if co[v['i']]['cfg']==cfg]
   tot={k:sum(int(v[k])for v in b)for k in ('n','active','writes','single')}
   agg.append(dict(part=part,cfg=cfg,count=len(b),**tot,portion=100*tot['single']/tot['writes']))
  for g,vs in sorted(bytask.items()):
   z={k:sum(int(r[k])for r in vs)for k in ('n','end','pair','zero','one')}
   out.append(dict(part=part,g=g,**z))
 assert np.unique(table[active],axis=0).shape[0]==708
 for name,v in [('roles',out),('slots',rows),('coverage',agg)]:
  if save:save27(name,v)
  else:assert tab27(name)==[{k:str(y)for k,y in z.items()}for z in v]
 return missing,paired,slot,a,agg
if __name__=='__main__':
 m,ids,a,c,g=reachable()
 print('slots',len(m),len(ids));print(g)

