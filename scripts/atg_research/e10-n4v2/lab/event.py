from params import *
def example():
 odds=(cm/'NXOdds.h').read_text()
 ratios=[(int(x),int(y))for x,y in re.findall(r'\{(\d+),(\d+)\}',odds)];assert len(ratios)==97
 case='LB_BQMall_s64_f32_q32'
 file=traces/case/'n4.dat';assert sha(file)==rd(file.parent/'ok.json')['hash']
 with file.open('rb')as f:
  for i in range(50000):
   c,r,y,k,x=struct.unpack('<HHBB162s',f.read(168))
   if k==1 and x[66]>=3 and x[2] and x[3] and 95<r<430:break
 spec=ix(read('banks'),'mode','axis')
 table=rd(models/spec['63','1']['model'])['rules'];q=[]
 for t,a in enumerate(table):
  addr=sum(int(x[j]<=h)<<b for b,(j,h)in enumerate(zip(a['fields'],a['thresholds'])))
  q.append(dict(table=t,fields=a['fields'],cuts=a['thresholds'],values=[x[j]for j in a['fields']],address=addr,score=a['weights'][addr]))
 total=sum(v['score']for v in q);z=min(192,max(0,total+97))>>1
 p,n=ratios[z];a=(2*r+1)*p;b=(1023-2*r)*n
 t=dict(case=case,ix=i,mode=63,id=c,r=r,axis=k,other_group=x[66],actual=y,obs=list(x),sum=total,grid=z,p=p,q=n,final=(a<<9)//(a+b),rows=q)
 put(meta/'example.json',t)
 print({k:v for k,v in t.items()if k not in ('obs','rows')})
 print(q[0], [v['score']for v in q])
if __name__=='__main__':example()
