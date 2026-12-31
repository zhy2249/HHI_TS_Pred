from params import *
def learn(j):
 a=[t for t in read('shards')if int(t['kind'])==j]
 cut=sum(int(t['n'])for t in a if t['role']=='fit')
 w=meta/f'weight{j}.txt'
 put(w,str(cut)+'\n'+''.join(f"{q['start']} {q['end']} {q['weight']}\n" for q in a))
 for m in order():
  f=models/f'h{m}_{j}.json';dest=models/f'd{m}_{j}.json'
  if dest.exists():continue
  while not f.exists():
   time.sleep(3)
  q=rd(f)
  # Use teacher cut relevance from training titles only. Redundant high-frequency cuts are capped.
  cuts=[];ct=cc.Counter()
  for i,b,g in q['candidates']:
   if ct[i]<12:cuts.append((i,b));ct[i]+=1
   if len(cuts)>=144:break
  assert all(i in col(m,j)for i,b in cuts)
  wp=root/'dense'/str(j)/str(m);path=wp/'conditions'
  put(path,''.join(f'{i} {b}\n'for i,b in cuts))
  t=run([root/'bin/train_dense',j,models/f'in{j}',w,path,wp/'weights',m],wp,'fit',[2,5,8,11][j])
  out=(wp/'weights').read_text().splitlines()
  keep,gain,best=out[0].split()
  rules=[]
  for line in out[2:]:
   v=list(map(int,line.split()));assert len(v)==76
   rules.append(dict(fields=v[:12:2],thresholds=v[1:12:2],weights=v[12:]))
  assert len(rules)==int(keep)
  put(dest,dict(axis=j,mask=m,n=int(keep),gain=float(gain),best=float(best),shared=0,curve=list(map(float,out[1].split())),rules=rules,kept_input=len(cuts)))
  log('D',m,j,keep,round(float(gain),6),round(t['cpu'],2),t['kib'])
if __name__=='__main__':learn(int(sys.argv[1]))
