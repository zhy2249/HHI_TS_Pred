from four import *
def analyze(part):
 z=take("arc_"+part)
 raw={r['i']:r['digest']for r in take('record_'+part)}
 arr=[]
 for (i,label,w),u in by(z,lambda r:(r['i'],r['label'],r['width'])).items():
  m=co[i];assert len(u)==49 and len(set(v['task']for v in u))==49;assert m['part']==part
  r=u[0];den=int(m['bits'])
  num=lambda k:sum(float(v[k])for v in u)
  sq=lambda keys:sum(float(v['gain'])for v in u if int(v['task'])in keys)*100./den
  if label=='Anchor'and w=='8':
   assert r['digest']==raw[i] and num('changed')==0
  a=dict(i=i,label=label,width=w,seq=m['seq'],cfg=m['cfg'],qp=m['qp'],base=r['base'],slots=r['slots'],state=32+28*int(r['base'])+2*int(r['slots']))
  v=num('gain')*100./den
  a.update(extra=v,total=num('total')*100./den,site=sq([48]),ep=sq(range(37,48)),rest=sq(range(37)),commits=num('commits'),active=num('n'),diff=num('changed'),digest=r['digest'])
  assert abs(a['site']+a['ep']+a['rest']-v)<1.e-8
  arr.append(a)
 export('arc_'+part+'_points',arr)
 vals=report(arr,['extra','total','site','ep','rest','state'],['label','width'])
 for v in vals:
  l=[q['extra']for q in arr if q['label']==v['label'] and q['width']==v['width']and q['cfg']==v['cfg']]
  v.update(wins=sum(z>1.e-8 for z in l),lo=min(l),hi=max(l))
 export('arc_'+part+'_roll',vals)
 for k,u in by(vals,lambda r:r['label']).items():
  print(k,int(u[0]['state']),*[f"{q['width']}{q['cfg']} {q['extra']:+.5f}" for q in u])
if __name__=='__main__':analyze(sys.argv[1])
