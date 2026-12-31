from data import *
r0=root/'path6';tb=r0/'tables';wk=r0/'work';srcdir=r0/'lab';dist=r0/'release'
def export(tag,l):
 l=list(l);dest=tb/(tag+'.csv');temp=dest.with_suffix('.wip')
 with temp.open('w')as h:
  w=csv.DictWriter(h,list(l[0]),lineterminator='\n');w.writeheader();w.writerows(l);h.flush();os.fsync(h.fileno())
 temp.replace(dest)
def take(tag):return read(tb/(tag+'.csv'))
co={r['i']:r for r in load('cohort')}
def compile6(tag,flags=[]):
 subprocess.run(['g++','-I'+str(root/'path5/lab'),'-I'+str(root/'path4/lab'),'-I'+str(root/'path3/lab'),'-I'+str(root/'path2/lab'),'-I'+str(lab),'-std=c++17','-march=native','-O3','-Wall','-fopenmp',*flags,srcdir/(tag+'.cpp'),'-o',wk/tag],check=True)
def report(points,fields,groups):
 res=[]
 for name,rec in by(points,lambda r:tuple(r[k]for k in groups+['cfg'])).items():
  sub=by(rec,lambda v:v['seq'])
  q=dict(zip(groups+['cfg'],name));q.update(n=len(rec),clips=len(sub))
  for k in fields:q[k]=mean(mean(float(w[k])for w in rows)for rows in sub.values())
  res.append(q)
 return res
