from train import *
def special(j,core,runname,repeat):
 new=runname+str(j)
 orig=(models/('T'+str(j)+'.par')).read_text().splitlines()
 n=int(orig[1]);c=orig[0].split()
 if repeat:
  units=int(c[3]);c[6]='-1';c[8]='4';c[9]='.8'
  lookup={tuple(map(int,q.split())):k for k,q in enumerate(orig[2:2+n])}
  ops=rd(models/('T'+str(j)+'.json'))[0]['tables']
  lines=orig[1:2+n]+[' '.join(str(lookup[tuple(p)])for p in u['tests'])for u in ops]
 else:
  t={3:72,4:70,5:56,11:46,12:54,13:54}
  units=t[j]
  c=f'{j} 0 1362 {units} 198656 6 430 1.0 5 1.2'.split()
  vv=sorted([v.split()for v in (models/('cuts'+str(j))).read_text().splitlines()],key=lambda x:-float(x[2]))[:430]
  lines=[str(len(vv))]+[' '.join(q[:2]) for q in vv]
 opt=['8 5 1 .95','4 5 1 .95','8 4 .95 .90']
 inp=models/(new+'.par');o=models/(new+'.txt');done=models/(new+'.json')
 if done.exists()and done.stat().st_size and len(rd(done))==len(opt):return
 put(inp,'\n'.join([' '.join(c),*lines,*opt])+'\n')
 log('fit',new);m=run([root/'bin/learn',inp,o],root,'log/train'+new,core)
 it=iter(o.read_text().splitlines());result=[]
 for ty in opt:
  rec=next(it).split();tab=[]
  for _ in range(units):
   v=list(map(int,next(it).split()));assert len(v)==78
   tab.append(dict(tests=list(zip(v[2:14:2],v[3:14:2])),weights=[v[0]*a+v[1]for a in v[14:]],step=v[0],lo=v[1]))
  result.append(dict(bank=j,config=ty,trial_score=float(rec[4]),n=int(rec[6]),tables=tab))
 put(done,result);os.fsync(os.open(done,os.O_RDONLY));cold(models/('data'+str(j)));log('done',new,round(m['cpu'],2))
def test(x):
 from price import get,replay,report,series
 trials=[series(f'{x}{z}N{t}',t,500*(1+int(x=='U'))+z*10+t,{j:get(j,x,z)for j in banks[t]})for z in range(3)for t in (6,5)]
 report(x,replay(trials,x,False,2))
if __name__=='__main__':
 for x in ['D','U']:
  def lane(i):
   for j in ([3,11],[4,12],[5,13])[i]:
    special(j,i*2,x,x=='D')
  with cf.ThreadPoolExecutor(3) as pool:list(pool.map(lane,[0,1,2]))
  test(x)

