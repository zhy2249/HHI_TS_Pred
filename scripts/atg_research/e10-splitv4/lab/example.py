from export import *
def odds():
 return [tuple(map(int,z)) for z in re.findall(r'\{(\d+),(\d+)\}',(cm/'N1Odds.h').read_text())]
def score(obs,r,odds0):
 result=[]
 for i in [620,120,121,127,220,221,223,227,327,427]:
  f,q,w=pick(i,0);rows=[]
  for z in sorted(q['rules'],key=lambda v:v.get('power',0)):
   ad=sum((obs[t]<=u)<<j for j,(t,u) in enumerate(zip(z['fields'],z['thresholds'])))
   weight=z['weights'][ad];e=z.get('power',0)
   if w==4:
    pair=ad&~1
    raw=(z['weights'][pair]&15)|((z['weights'][pair+1]&15)<<4)
    shift=4*(ad&1)
    assert (((raw>>shift)&15)^8)-8==weight
   rows.append([ad,weight,e,weight*(1<<e)])
  v=sum(w[-1]for w in rows);g=max(0,min(192,97+v))>>1
  p,q=odds0[g];a=(r*2+1)*p;b=(1023-2*r)*q
  final=512*a//(a+b);assert 0<=final<512
  if g==48:assert final==r
  result.append(dict(mode=i,table=rows,total=v,grid=g,p=p,q=q,final=final))
 return result
def create():
 key='LB_BQMall_s64_f32_q32';seq=traces/key/'split.dat'
 assert sha(seq)==next(t for t in read('test_trace')if t['case']==key)['trace']
 with seq.open('rb')as f:
  for j in range(10000):
   dat=f.read(228);obs=list(dat[4:]);r=int.from_bytes(dat[2:4],'little')
   if obs[0]>=10 or not obs[155]or not obs[165]:continue
   records=score(obs,r,odds())
   if len({a['final'] for a in records if a['mode']in [127,227,327]})<3:continue
   ex=dict(case=key,N1_zero_based=j,obs=obs,raw=r,y=dat[1],runs=records)
   put(meta/'example.json',ex)
   print(j,obs[0],r,dat[1],[(a['mode'],a['total'],a['grid'],a['p'],a['q'],a['final'])for a in records])
   return
 raise RuntimeError
if __name__=='__main__':create()
