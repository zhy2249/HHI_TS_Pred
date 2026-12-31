from thirteen import *
def pack():
 for k in [1,2,3,6,7,8,11,12,13]:
  K=[0,32,128,256][k%5];mode=k//5
  data=(work13/('code'+str(k)+'.bin')).read_bytes()
  L=1362+K*8;assert len(data)==L+37*30
  assert not any(data[1362:1370])
  W=bytearray()
  for i in range(37):
   z=data[L+i*30:L+i*30+30];j=[0,2,14][mode]
   assert not any(z[:16]+z[16+j:])
   W+=z[16:16+j]
  W+=data[:L]
  with (work13/('atom'+str(k)+'.dat')).open('wb')as f:f.write(W);f.flush();os.fsync(f.fileno())
def score():
 v=tab13('bound')
 for r in v:
  a=co[r['i']];assert a['part']=='select'
  r.update(seq=a['seq'],cfg=a['cfg'],qp=a['qp'])
 names=['id','centers','mode','fixed','extra'];fields=['score','early','changed']
 u=report(v,fields,names);c=report(v,fields,names+['seq']);save13('bound_clips',c)
 for item in u:
  def match(q):return item['id']==q['id']and item['cfg']==q['cfg']
  item.update(low=min(r['score']for r in c if match(r)),pos=sum(float(r['score'])>0 for r in v if match(r)))
  print(item['id'],item['cfg'],item['fixed'],item['extra'],*[round(item[k],6)for k in ['score','low','pos']])
 save13('bound_summary',u)
if __name__=='__main__':pack()if len(sys.argv)==1 else score()
