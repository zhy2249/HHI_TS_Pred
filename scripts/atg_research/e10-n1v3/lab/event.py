from export import *
def example():
 ratios=[(int(x),int(y))for x,y in re.findall(r'\{(\d+),(\d+)\}',(cm/'N1Odds.h').read_text())]
 assert len(ratios)==97;case='LB_BQMall_s64_f32_q32'
 file=traces/case/'n1.dat';assert sha(file)==rd(file.parent/'ok.json')['digest']
 rules=bank(63,0)[1]['rules']
 with file.open('rb')as f:
  for i in range(file.stat().st_size//132):
   valid,y,r,x=struct.unpack('<BBH128s',f.read(132))
   if valid==31 and x[0]<10 and 96<=r<416:break
  else:raise ValueError('no sample')
 scores=[]
 for t,a in enumerate(rules):
  addr=sum(int(x[j]<=h)<<b for b,(j,h)in enumerate(zip(a['fields'],a['thresholds'])))
  scores.append(dict(table=t,fields=a['fields'],cuts=a['thresholds'],values=[x[j]for j in a['fields']],address=addr,score=a['weights'][addr]))
 total=sum(v['score']for v in scores);z=min(192,max(0,total+97))>>1
 p,q=ratios[z];a=(2*r+1)*p;b=(1023-2*r)*q
 t=dict(case=case,ix=i,mode=63,id=x[0],r=r,axis=0,actual=y,obs=list(x),sum=total,grid=z,p=p,q=q,final=(a<<9)//(a+b),rows=scores)
 put(meta/'example.json',t);print({k:v for k,v in t.items()if k not in ('obs','rows')})
 print(scores[0],[v['score']for v in scores])
if __name__=='__main__':example()
