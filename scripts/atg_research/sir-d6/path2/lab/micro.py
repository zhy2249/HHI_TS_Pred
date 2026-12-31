from common import *
def measure():
 compile2('micro',['-DNDEBUG','-Wno-misleading-indentation','-Wno-unused-variable']);rows=[]
 tags=['S16','Mix4','Flux8','A4']
 check={(r['i'],r['code']):r['digest'] for r in take('equivalence')}
 prev={(r['i'],r['label']):r['hash'] for r in load('local_clock')}
 for v in take('live'):
  i=v['i'];c=co[i];assert c['part']=='select'
  for j,order in enumerate([(0,1,3,2),(1,2,0,3),(2,3,1,0),(3,0,2,1)]):
   for pos,ix in enumerate(order):
    label=tags[ix];app=work/'a4time'if ix==3 else work/'s16time'if ix==0 else wk/'micro'
    arg0='shift'if ix==0 else label
    a=subprocess.run(['taskset','-c','4',app,arg0,i if ix!=3 else f"bvi/{int(i):03d}/sample.rich"],cwd=d5 if ix==3 else root,text=True,capture_output=True,check=True)
    n,digest,time=a.stdout.split();assert n==v['n']
    expected=prev[i,arg0]if ix in (3,0)else check[i,'Mix' if ix==1 else 'Flux']
    assert expected==digest
    rows.append(dict(i=i,seq=c['seq'],cfg=c['cfg'],qp=c['qp'],label=label,cycle=j,position=pos,n=n,rows=digest,ns=time,unit=float(time)/int(n),app=sha(app)))
  export('elapsed',rows)
  print(i,*[round(median(a['unit']for a in rows if a['i']==i and a['label']==k),3)for k in tags],flush=True)
def result():
 points=[]
 for i,r in by(take('elapsed'),lambda x:x['i']).items():
  assert len(r)==16
  row={k:r[0][k]for k in ['i','seq','cfg','qp','n']}
  for name,x in by(r,lambda v:v['label']).items():
   assert sorted(int(a['position'])for a in x)==[0,1,2,3]
   row[name]=median(float(q['unit'])for q in x)
  points.append(row)
 export('timings',points)
 for name in ['A4','S16','Mix4','Flux8']:print(name,mean(a[name]for a in points))
if __name__=='__main__':measure();result()
