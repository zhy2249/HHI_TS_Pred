from core import *
bvi=rd(meta/'bvi.json');C={r['case']:r for r in rows(meta/'catalog.csv')}
info={**{k:t for k,t in rd(meta/'inputs.json').items()if k in C},**bvi}
order=[6,4,2,5,3]
def grab(k,pin):
 t=info[k];source=Path(t['file']);base=root/'traces'/k;app=root/'bin/Observer'
 isfit=k in bvi
 base.mkdir(exist_ok=True,parents=True)
 assert sha(source)==t['sha256']
 trial=dict(key=k,role=t['role'],src=t['sha256'],binary=sha(app),schema=sha(proj/'source/Lib/CommonLib/NXEngine.inl'))
 ok=base/'ok.json';data=[base/f'n{g}.dat'for g in order]
 if ok.exists():
  old=rd(ok);assert old['trial']==trial and old['digests']==[sha(p)for p in data];return old
 if isfit:(base/'reservoir.flag').touch()
 assert isfit==(base/'reservoir.flag').exists()
 res=run([app,'-b',source,'--SEIDecodedPictureHash=1'],base,'read',pin)
 hits=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',(base/'read.log').read_text(errors='replace'))
 assert hits==t['md5'] and len(hits)==int(t['frames']),(k,len(hits))
 stat=rows(base/'population.csv')
 for g,f in zip(order,data):
  assert f.stat().st_size==70*sum(int(r['kept'])for r in stat if int(r['task'])==g)
 x=dict(trial=trial,digests=[sha(p) for p in data],md5=len(hits),**res)
 put(ok,x)
 log('checked',k,len(hits),res['kib']);return x
def index0():
 digest=[];pop=[]
 for k,t in info.items():
  folder=root/'traces'/k
  q=rd(folder/'ok.json')
  digest.append(dict(case=k,role=t['role'],cfg=t['config'],frames=q['md5'],md5=q['md5'],kib=q['kib'],src=q['trial']['src'],**{f'N{g}':h for g,h in zip(order,q['digests'])}))
  for r in rows(folder/'population.csv'):pop.append(dict(case=k,role=t['role'],cfg=t['config'],**r))
 write(tables/'trace.csv',digest);write(tables/'pop.csv',pop)
 for g in order:
  with (meta/f'train{g}.lst').open('w')as fp:
   for k,t in bvi.items():
    a=[int(r['n'])for r in pop if r['case']==k and int(r['task'])==g]
    print('../traces/'+k+'/n'+str(g)+'.dat',int(t['config']=='RA'),*a,file=fp)
  print(g,*[sum(int(r[j])for r in pop if r['role']==role and int(r['task'])==g)for role in ('bvi','test')for j in ('n','kept')])
if __name__=='__main__':
 assert len(info)==153 and len(bvi)==137
 assert all(not(any(v['sequence'] in k for v in C.values())) for k in bvi)
 with cf.ThreadPoolExecutor(2)as pool:
  def lane(i):
   for k in list(info)[i::2]:grab(k,2+4*i)
  list(pool.map(lane,[0,1]))
 index0()
