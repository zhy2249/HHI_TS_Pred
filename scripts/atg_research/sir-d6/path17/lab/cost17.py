from seventeen import *
def assess(write=True):
 a=tab17('cost')
 prev={(v['i'],v['label']):v for v in tab17('verified_select')}
 old={v['i']:v for v in tab16('trial')if v['model']=='Z4_71'and v['engine']=='384'}
 rows=[];checks=[]
 for i,v in by(a,lambda r:r['i']).items():
  val=by(v,lambda r:int(r['method']))
  assert set(val)==set(range(7))
  z=co[i];assert z['part']=='select'
  for k,b in val.items():
   name=b[0]['label'];prior=old[i]['digest']if not k else prev[i,name]['digest']
   assert {w['hash']for w in b}=={prior}and len({w['bytes']for w in b})==1
   checks.append(dict(i=i,label=name,method=k,n=b[0]['n'],events=b[0]['hash'],object=b[0]['bytes']))
   if len(b)==1:continue
   assert len(b)==8 and sorted(int(q['order'])for q in b[1:])==list(range(7))
   ns=lambda q:median(float(r['cpu'])*1e9/int(r['n'])for r in val[q][1:])
   rows.append(dict(i=i,cfg=z['cfg'],seq=z['seq'],qp=z['qp'],label=name,method=k,layout='baseline'if not k else'wide'if k&1 else'packed',bytes=b[0]['bytes'],time=ns(k),vsSum=100*ns(k)/ns(0),layoutRatio=100*ns(k)/ns(k-1)if k and k%2==0 else 100.))
 assert len(checks)==175 and len(rows)==56
 out=[]
 for k,v in by(rows,lambda r:r['method']).items():
  w={name:v[0][name]for name in ['label','method','layout','bytes']}
  w.update(**{name:mean(r[name]for r in v)for name in ['time','vsSum','layoutRatio']},worst=max(r['vsSum']for r in v))
  print(k,w['label'],w['bytes'],*[round(w[s],3)for s in ['time','vsSum','worst','layoutRatio']])
  out.append(w)
 for k,v in [('cost_check',checks),('cost_points',rows),('cost_summary',out)]:
  if write:save17(k,v)
  else:assert tab17(k)==[{q:str(t)for q,t in z.items()}for z in v]
if __name__=='__main__':assess()
