from base import *
def plan():
 a=idx(get('train_index'),'case','group','task')
 m1=idx(get('learn'),'case','group','task')
 assert all(int(v['samples'])==int(m1.get(k,{'n':'0'})['n'])for k,v in a.items())
 true=by(at(u,'parts'),lambda x:(x['case'],x['version']))
 ctc=by(get('baseline'),lambda x:x['case'])
 for k,v in ctc.items():
  for key,r in [('n','n'),('base','raw_cost'),('bits','parent_cost')]:
   assert abs(sum(float(y[key]) for y in v)-sum(float(y[r])for y in true[k,'567']))<1e-5
 info=idx(get('bvi'),'case');raw=idx(get('cases'),'case')
 files=[]
 for role,tag in [('b','learn'),('v','test_index')]:
  rows0=by(get(tag),lambda r:(r['group'],r['case']))
  s=[]
  for (gi,k),v in rows0.items():
   score=[0]*4
   cfg=(info if role=='b' else raw)[k,]['cfg']
   for val in v:
    key=gi,val['task'];count=int(val['n'])
    score[int(val['task'])]=int(a[(k,)+key]['population'])/count if role=='b'else 1
   size=sum(int(y['n'])for y in v)
   mid=int(v[0]['num'])
   fit=int(role=='b' and info[k,]['role']=='screen')
   s.append(f"{gi} {mid} {size} {fit} {int(cfg=='RA')} "+' '.join(map(str,score))+'\n')
  write(meta/f'{role}.txt',''.join(s))
  for path in sorted(work.glob(role+'*.data')):
   files.append(dict(file=path.name,sha=sha(path),bytes=path.stat().st_size))
 save('aligned',files)
 for f0 in range(20):
  if f0==12:continue
  pop=[x for x in a.values() if int(x['group'])==f0]
  print(f0,sum(int(x['samples'])for x in pop),sum(int(x['population'])for x in pop))
if __name__=='__main__':plan()
