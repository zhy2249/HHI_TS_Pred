from eleven import *
import numpy as np
D=56;W=D*(D+1)//2
format11=np.dtype([('task','u2'),('n','u2'),('frame','u4'),('g','f4',D),('C','f4',W)])
assert format11.itemsize==6616
def mapped(i):
 f=work11/(str(i)+'.mom')
 assert f.stat().st_size%6616==0
 return np.memmap(f,mode='r',dtype=format11)
def records():
 data=[]
 for part in ['train','select']:
  vetted=[x for x in tab10('verified_'+part)if x['label']=='Scale8']
  rec=[]
  for x in vetted:
   i=x['i'];a=mapped(i)
   assert (a['task']<49).all()and np.all((a['n']>0)&(a['n']<=256))
   assert (a['n'].sum()==int(x['active'])and a['frame'].max()==int(x['frames'])and a['frame'].min()==1 and (a['frame'][1:]>=a['frame'][:-1]).all()),i
   ix=np.argsort(a['task'].astype('i4')+50*a['frame'],kind='stable')
   r=a[ix][['task','n','frame']]
   assert not np.any((r['frame'][:-1]==r['frame'][1:])&(r['task'][:-1]==r['task'][1:])&(r['n'][:-1]!=256))
   rec.append(dict(i=i,frames=x['frames'],n=x['active'],count=len(a),bytes=a.dtype.itemsize))
  if part=='train':save11('packets_train',rec)
  else:assert rec==[{k:int(u)if k in ['count','bytes']else u for k,u in v.items()}for v in tab11('packets_select')]
  print(part,len(rec),sum(int(x['n'])for x in rec),sum(x['count']for x in rec))
def teachers():
 src=tab11('sc_0_13');rows=[]
 assert len(src)==50
 data={r['i']:r for r in tab10('fresh_0_13')if r['model']=='C16_0_13'}
 assert sha(work11/'teacher/C16_0_13.bin')==sha(work10/'fresh/C16_0_13.bin')
 for i,q in by(src,lambda r:r['i']).items():
  a,b=q;assert a['hash']==data[i]['hash']and a['cost']==data[i]['cost']
  u=co[i];fields=['bits','control','coeff','ep'];d=[100*(float(b[k])-float(a[k]))/int(u['bits'])for k in fields]
  assert abs(sum(d[1:])-d[0])<1e-6
  rows.append(dict(i=i,cfg=u['cfg'],seq=u['seq'],qp=u['qp'],**dict(zip(fields,d))))
 save11('teacher_points',rows)
 out=report(rows,fields,[]);save11('teacher',out);print(out)
if __name__=='__main__':
 for a in sys.argv[1:]:dict(packets=records,teacher=teachers)[a]()
