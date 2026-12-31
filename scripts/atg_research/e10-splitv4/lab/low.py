from scope import *
def learn(pair,pin):
 b,m=pair
 path=models/f't{b}_{m}.json'
 if path.exists():return
 h=rd(models/f'h{b}_{m}.json');cuts=[];used=cc.Counter()
 for i,th,g in h['candidates']:
  if used[i]<12:
   cuts.append((i,th));used[i]+=1
  if len(cuts)==144:break
 assert all(i in fields(b,m)for i,_ in cuts)
 wp=root/'fit'/str(b)/str(m);start=time.time()
 put(wp/'cuts',''.join(f'{i} {j}\n'for i,j in cuts))
 u=run([root/'bin/trainlut',models/'in0',meta/'weights.lst',wp/'cuts',wp/'out'],wp,'train',pin)
 record={};a=iter((wp/'out').read_text().splitlines())
 for family in (1,3,2,4):
  k,prec,gain=next(a).split();prec=int(prec);k=int(k)
  assert k==[0,22,38,22,44][family] and prec==(8 if family==1 else 4)
  rules=[]
  for z in range(k):
   p=list(map(int,next(a).split()));assert len(p)==77
   assert 0<=p[0]<=3 and min(p[13:])>=-(1<<(prec-1))and max(p[13:])<(1<<(prec-1))
   rules.append(dict(power=p[0],fields=p[1:13:2],thresholds=p[2:13:2],weights=p[13:]))
  record[str(family)]=dict(n=k,precision=prec,dev=float(gain),rules=rules)
 assert next(a,None)==None
 def address(q):return [(z['fields'],z['thresholds'])for z in q['rules']]
 for key,value in record.items():assert address(value)==address(record['4'])[:value['n']]
 if not m:
  orig=rd(v3/f'models/d{base_mask(b)}_0.json')
  assert address(orig)==address(record['1'])[:orig['n']]
 put(path,dict(background=b,extra=m,source=sha(models/f'h{b}_{m}.json'),variants=record,kept=len(cuts)))
 log('tables',b,m,*[round(record[str(j)]['dev'],6)for j in (1,3,2,4)],round(time.time()-start,1),u['kib'])
def main():
 pending=list(jobs());futures={};pins=[1,5,9,11]
 with cf.ThreadPoolExecutor(4)as pool:
  while pending or futures:
   for f in list(futures):
    if f.done():pins.append(futures.pop(f));f.result()
   for pair in pending[:]:
    if not pins:break
    b,m=pair
    if not (models/f'h{b}_{m}.json').exists():continue
    pin=pins.pop(0);futures[pool.submit(learn,pair,pin)]=pin;pending.remove(pair)
   if pending or futures:time.sleep(2)
 log('all budgets done')
if __name__=='__main__':main()
