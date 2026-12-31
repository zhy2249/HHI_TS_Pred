from env5 import *
base=rd(meta/'original.json')
fd=read('fields');spec={int(r['field']):int(r['col'])for r in fd}
params=dict(a=(4,4,.85,.92),h=(4,4,0,.92),b=(3,4,.85,.92),i=(8,4,.85,.92),d=(4,4,1,.92))
axes=[(0,10,30),(10,25,26),(10,16,9),(16,21,10),(21,25,7)]
def configs(j):
 g=int(j>0)
 if j>1:return [('Split',j)]
 return [(e,j)for e in ('Fixed','Rich','Raw','Wide','Legacy','NoR','NoF','NoA','Tied','NoH')]
def train(name,j,pin):
 g=int(j>0)
 folder=root/'work'/f'{name}{j}';folder.mkdir(parents=True,exist_ok=True)
 inp=folder/'in';dst=folder/'out';code=folder/'record.json'
 a,b,k=axes[j]
 it=0;ns=107520;mx=[132,119][g];quota=mx;num=232;sf=.85
 if name=='Fixed':quota=-1
 if name=='Raw':sf=0
 if name in ('Wide','Tied'):it=6
 if name=='Tied':quota=[90,77][g]
 if name in ('Split',):ns=98304
 if name in ('Fresh','Shift','Deep','Shape','Near','Trim','Plus','Decomp'):
  ns=212992;it=6;num=286
 if name in ('Deep','Trim','Plus'):it=10
 if name=='Trim':quota=[96,85][g]
 if name=='Plus':num=408
 if name=='Decomp'and j>1: ns=114688
 cuts=[];count=cc.Counter();rows0=[]
 if quota<0:
  for t in base[g]['tables']:
   v=[]
   for i,cut in t['tests']:
    z=(spec[i],cut)
    if z not in cuts:cuts.append(z)
    v.append(cuts.index(z))
   rows0.append(' '.join(map(str,v)))
 else:
  for u in read('splits'+str(g)):
   i=int(u['field'])
   if name=='Legacy'and not int(fd[int(u['col'])][['SF','type'][g]]):continue
   if name=='NoR'and 74<=i-176<106:continue
   if name=='Shape'and 89<=i-176<106:continue
   if name=='Near'and u['group']in ('V','R','M','X','G'):continue
   if name=='NoF'and u['group']=='F':continue
   if name=='NoH'and u['group']=='H':continue
   if name=='NoA'and u['group']=='A':continue
   if count[i]>=16:continue
   count[i]+=1;cuts.append((int(u['col']),int(u['cut'])))
   if len(cuts)>=num:break
 variant={'Fresh':'abih','Deep':'ab','Plus':'ab','Fixed':'ah','Rich':'ahbid','Raw':'h','Wide':'a','Split':'a'}.get(name,'a')
 inptext='\n'.join([f'{g} {a} {b} {k} {ns} {it} {quota} {sf} 8 1.65',str(len(cuts)),*[f'{p} {c}'for p,c in cuts],*rows0,*[' '.join(map(str,params[v]))for v in variant]])+'\n'
 put(inp,inptext)
 stamp=dict(data=sha(inp),exe=sha(bin0/'train5'),teacher=sha(meta/f'teacher{g}.json'))
 if code.exists() and rd(code)['id']==stamp:
  z=rd(code);assert z['id']==stamp
  return
 log('start',name,j,len(cuts))
 result=run([bin0/'train5',inp,dst],root,f'log/{name}{j}',pin)
 it0=iter(dst.read_text().splitlines());records=[]
 for sign in variant:
  typ,sweeps,mix,rate,delta,tr,n=next(it0).split();m=int(typ)
  assert m==params[sign][0]
  tables0=[];bias=0
  for t in range(k):
   raw=list(map(int,next(it0).split()));assert len(raw)==78
   s,o=raw[:2];bias+=o
   tests=[[int(fd[c]['field']),u]for c,u in zip(raw[2:14:2],raw[3:14:2])]
   values=raw[14:]
   assert min(values)>=0 and max(values)<(256 if m==8 else 16)
   tables0.append(dict(tests=tests,unit=s,weights=values))
  if quota<0:assert [r['tests']for r in tables0]==[r['tests']for r in base[g]['tables']]
  key=f'{name}{j}{sign}'
  put(models/f'{key}.json',dict(g=j,bias=bias,tables=tables0))
  records.append(dict(name=name,axis=j,sub=sign,key=key,soft_addr=sf,soft_value=float(mix),scheme=m,ops=len(cuts),tr=int(tr),total=int(n),dev_gain=float(delta),cpu=result['cpu'],peak=result['kib']))
  log(name,j,sign,round(float(delta),7),result['kib'],round(result['cpu'],1))
 assert next(it0,None)==None
 put(code,dict(id=stamp,rows=records))
def poolrun(seq,cores):
 with cf.ThreadPoolExecutor(len(cores))as pool:
  def lane(u):
   for item in seq[u::len(cores)]:train(*item,cores[u])
  list(pool.map(lane,range(len(cores))))
if __name__=='__main__':
 jj=[('Fixed',0),('Fixed',1),('Rich',0),('Rich',1),('Wide',0),('Wide',1)]
 jobs=[z for j in range(5)for z in configs(j)]
 seq=jj+[('Split',i)for i in (2,3,4)]+[v for v in sorted(jobs)if v not in jj and v[1]<=1]
 assert sorted(seq)==sorted(jobs)
 while not all((meta/f'teacher{g}.json').exists()for g in [0,1]):time.sleep(2)
 poolrun(seq,[0,2,4,6,8,10])
 write(tables/'development.csv',sum([rd(root/'work'/f'{n}{j}/record.json')['rows']for n,j in seq],[]))
 log('completed',len(seq))
