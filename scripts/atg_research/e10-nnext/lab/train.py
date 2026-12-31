from common import *
import math,zlib,numpy as np
models=root/'models'
counts={3:48,4:48,5:36,2:72,11:27,12:32,13:36,6:36,7:40}
def prep(j,core):
 k=str(j);temp=E/'study'/k/'R2.json'
 assert sha(temp)==rd(temp.parent/'freeze.json')['R2']
 tree=rd(temp);vv=rows(tables/'banks.csv');t=next(x for x in vv if x['bank']==k and x['stage']=='R2')
 assert sha(temp)==t['sha256']
 a=sorted([x for x in roles if int(x['bank'])==j and int(x['sample'])],key=lambda x:x['role']=='dev')
 train=sum(int(x['sample'])for x in a if x['role']=='train');ntot=sum(int(x['sample'])for x in a)
 assert ntot==int(tree['trained'])
 if (models/('ok'+k)).exists()and (models/('data'+k)).is_file():return
 log('prep',j,ntot)
 put(models/('guide'+k),str(len(tree['forest']))+'\n'+''.join(str(len(arr))+'\n'+''.join('%d %d %d\n'%tuple(r)for r in arr)for arr in tree['forest']))
 for q in a:
  info=bvi[q['case']];assert info['sha256']==q['source']
  q['bits']=count(Path(info['file']).read_bytes())
 for role in ('train','dev'):
  subset=[q for q in a if q['role']==role]
  for c in ('LB','RA'):
   w=[q for q in subset if q['cfg']==c]
   mean=med(x['bits']for x in w)
   for q in w:
    raw=int(q['events'])/int(q['sample'])
    q['weight']=raw*min(5,max(.2,mean/q['bits']))**.5
   den=sum(q['weight']*int(q['sample'])for q in w)
   for q in w:q['weight']*=.5*sum(int(q['sample'])for q in subset)/den
 with (models/('data'+k)).open('wb')as fp,(models/('w'+k)).open('wb')as wp:
  for q in a:
   path=E/'data'/q['case']/(k+'.z')
   assert sha(path)==q['feature_hash']
   ar=np.frombuffer(zlib.decompress(path.read_bytes()),dtype='<u2').reshape(-1,464)
   assert len(ar)==int(q['sample'])and (ar[:,0]==ar[:,3]).all()and np.max(ar[:,1])<=1
   fp.write(ar[:,1:].tobytes());wp.write(np.full(len(ar),q['weight'],dtype='<f4').tobytes())
 put(models/('n'+k),f'{train} {ntot} 463\n')
 run([root/'bin/teacher',j],root,'log/teacher'+k,core)
 assert (models/('teacher'+k)).stat().st_size==ntot*4
 dest=models/('finalteacher'+k)
 if not dest.exists():os.link(models/('teacher'+k),dest)
 write(tables/f'fold{j}.csv',a)
 put(models/('ok'+k),dict(n=ntot,teacher=sha(temp)))
def learn(j,core,name='T',numbers=None,quota=336,ns=181248,sweep=6,groupmask=None,ways=None):
 tag=name+str(j);inp=models/(tag+'.par');result=models/(tag+'.txt')
 if (models/(tag+'.frozen')).exists():return
 rules=[v.split()for v in (models/('cuts'+str(j))).read_text().splitlines()]
 vals=sorted([(int(f),int(c),float(g))for f,c,g in rules if groupmask is None or int(f) in groupmask],key=lambda t:-t[2])
 cuts=vals[:quota]
 assert len(cuts)>=6
 k=numbers or counts[j]
 spec=ways or [(8,5,.80,.90),(4,5,.80,.90),(8,5,0,.90)]
 files=[f'{j} 0 1362 {k} {ns} {sweep} {quota} 0.85 8 1.65',str(len(cuts)),*[f'{f} {c}'for f,c,g in cuts],*[' '.join(map(str,s))for s in spec]]
 put(inp,'\n'.join(files)+'\n');log('fit',tag,k,len(cuts))
 t=run([root/'bin/learn',inp,result],root,'log/train'+tag,core)
 it=iter(result.read_text().splitlines());out=[]
 for ty in spec:
  rec=next(it).split();tt=[]
  for _ in range(k):
   line=list(map(int,next(it).split()));assert len(line)==78
   vals=[line[0]*v+line[1]for v in line[14:]]
   assert min(vals)>=-128 and max(vals)<128
   tt.append(dict(tests=list(zip(line[2:14:2],line[3:14:2])),weights=vals,step=line[0],lo=line[1]))
  out.append(dict(bank=j,config=ty,trial_score=float(rec[4]),n=int(rec[6]),tables=tt))
 put(models/(tag+'.json'),out);put(models/(tag+'.frozen'),dict(sha=sha(models/(tag+'.json')),elapsed=t['wall'],peak=t['kib']))
 log('done',tag,round(t['cpu'],1),t['kib'],[round(q['trial_score'],6)for q in out])
if __name__=='__main__':
 def lane(i):
  for j in [[3,2,6],[4,11,7],[5,12,13]][i]:
   cpu=2+2*i;prep(j,cpu);learn(j,cpu)
 with cf.ThreadPoolExecutor(3)as p0:list(p0.map(lane,[0,1,2]))

