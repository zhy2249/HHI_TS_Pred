from design import *
from generate import stages
from validate import measure
def process(k,raw,ev,frames,core,force=False):
 q=root/'open'/k;inp=q/'score.dat';out=q/'packed.dat';work=q/'cost.csv';mark=q/'ok.json'
 dig=dict(evaluator=sha(root/'bin/Audit'),raw=sha(raw),trace=sha(ev),replay=sha(root/'bin/integer'),params=sha(meta/'delivery.json'))
 if mark.exists()and not force:
  prev=rd(mark);assert prev['id']==dig and prev['cost']==sha(work)
  return rows(q/'points.csv')
 a=run([root/'bin/Audit','-b',raw,'--SEIDecodedPictureHash=1'],q,'read',core)
 md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(q/'read.log').read_text())
 assert len(md)==frames
 if k in cat:
  assert md==cases[k]['md5']and dig['raw']==cat[k]['source']
  assert dig['trace']==rd(ev.parent/'ok.json')['digest']
 b=run([root/'bin/integer',ev,inp,out,work],q,'price',core)
 assert f'checked {frames} frames 22 streams'in(q/'price.log').read_text()
 source=raw.read_bytes();tags=[255]+[j*10+t for z,j in stages for t in range(1,8)]
 points=[];pilot={}
 for i,v in payload(source,out,tags,frames):
  if i==255:assert source==v;continue
  j,t=divmod(i,10);z=stages[j-2][0];cand=signal(v,mid(z,j,t))
  assert len(v)+3*(1+(k in cat and cat[k]['config']=='RA'and cat[k]['sequence']=='Johnny' or frames==41))==len(cand)
  if k in cat:points.append(point(z,j,t,k,source,cand,v))
  else:pilot[i]=cand
 checks=dict(id=dig,frames=frames,cost=sha(work),scores=sha(inp),cpu=a['cpu'],kib=a['kib'],bytes=inp.stat().st_size,raw_match='pass',integer_inverse='pass')
 inp.unlink();out.unlink()
 if k in cat:
  assert len(points)==21
  write(q/'points.csv',points);put(mark,checks)
  log('integer',k,frames,round(a['cpu'],2),a['kib'])
  return points
 return pilot
def probe(cfg,base,n):
 return process('pilot'+cfg,base/'v.bin',s2/'tests/native'/cfg/'trace/events.dat',n,10,True)
def evaluate():
 def lane(i):
  ans=[]
  for k in list(cat)[i::2]:ans+=process(k,Path(cases[k]['file']),s2/'traces'/k/'events.dat',int(cat[k]['frames']),2+4*i)
  return ans
 with cf.ThreadPoolExecutor(2)as pool:points=sum(pool.map(lane,[0,1]),[])
 assert len(points)==336
 write(tables/'open_points.csv',points)
 write(tables/'work.csv',[dict(case=k,cfg=cat[k]['config'],**q)for k in cat for q in rows(root/'open'/k/'cost.csv')])
def verify():
 allv=idx(read('open_points'),'case','method')
 def lane(i):
  ans=[]
  for t in [7,1,6,4,2,5,3]:
   for z,g in [('R3',3),('R2',2),('NT',4)]:
    for k in list(cat)[i::4]:
     chk=k in ('LB_BQMall_s64_f32_q32','RA_Johnny_s64_n33_q32')
     expected=allv[k,name(z,g,t)]['digest']
     ans.append(measure(root/'checks'/k,4,k,z,g,t,i*2, 'open',expected,chk))
   log('decoded',i,t,len(ans))
  return ans
 with cf.ThreadPoolExecutor(4)as pool:v=sum(pool.map(lane,range(4)),[])
 write(tables/'verify_open.csv',v)
if __name__=='__main__':
 if 'verify'in sys.argv:verify()
 else:evaluate()
