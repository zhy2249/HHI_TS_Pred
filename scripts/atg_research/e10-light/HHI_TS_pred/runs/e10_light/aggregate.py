from pathlib import Path as P
import json,csv,statistics as st,os
import clinic as c
def read(n):return list(csv.DictReader(open(n)))
v=P('verify');curves=read(v/'curves.csv')
sumrows=[]
for ref,m in [('cur',a)for a in c.ind if a!='cur']+[('old1','g1'),('old2','g2'),('old3','g3'),('g2','g3')]:
 rs=[a for a in curves if (a['reference'],a['method'])==(ref,m)]
 assert len(rs)==7 and {r['title']for r in rs}==set(c.hub.TITLES)
 for cat in ['C','E','CE']:
  q=[r for r in rs if r['category'] in cat]
  assert len(q)==dict(C=4,E=3,CE=7)[cat]
  for r in q:
   a,b,d,e=(float(r['bd_'+x+'_pct'])for x in ['y','u','v','611'])
   assert abs((6*a+b+d)/8-e)<1e-9
  sumrows.append(dict(scope='CE32',category=cat,reference=ref,method=m,sequences=len(q),wins=sum(float(z['bd_611_pct'])<0 for z in q),**{k:st.mean(float(z[k])for z in q) for k in c.hub.BD}))
c.hub.dump(v/'means.csv',sumrows)
for r in sumrows:
 if r['category']=='CE':print(r['method'],'vs',r['reference'],*[round(r[k],5)for k in c.hub.BD])
items=[]
for z in read(v/'points.csv'):
 m=z['name'];case=z['case']
 p=c.ind[m][case]
 z['evidence']='native_current' if m=='cur' else 'fixed_path_replay_and_native_decode'
 z['source']={'cur':'Current','old1':'A0/VRM','old2':'A0/PHSFAK','old3':'A0/PHSFAKVRM','g1':'VRM-L','g2':'E102/W1','g3':'U3/deep'}[m]
 assert p['status']=='replay_decoded' or m in ['cur','g1']
 if m in ['g1','g2','g3']:
  assert (v/m/case/'receipt.json').is_file()
  ref=json.loads((v/m/case/'receipt.json').read_text())
  assert (ref['stream'],ref['samples'],ref['md5'])==(z['sha256'],c.checks[case],32)
 items.append(z)
c.hub.dump(v/'detail.csv',items)
print(len(items),'observations')
