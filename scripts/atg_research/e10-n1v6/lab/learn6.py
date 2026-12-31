from scope6 import *
def prepare():
 for d in read('capture'):
  k=d['case'];assert d['source']==origin(k)['sha256'] and d['trace']==sha(trace(k))
 ar=[]
 for g in (0,1):
  t=rd(v5/f'metadata/teacher{g}.json');d=rows(v5/'tables/integrity.csv')[g]
  for k in ('data','w','teacher','finalteacher','n'):
   src=v5/'models'/f'{k}clip{g}';sig=sha(src)
   if k=='data':assert sig==d['data']
   if k=='teacher':assert sig==t['initial']
   if k=='finalteacher':assert sig==t['sha']
   reuse(models/src.name,src)
   ar.append(dict(bank=g,key=k,sha=sig,bytes=src.stat().st_size))
  shutil.copy2(v5/f'tables/splits{g}.csv',tables/f'splits{g}.csv')
 write(tables/'inputs.csv',ar)
 write(tables/'dictionary.csv',[dict(**q,source6=sym(fieldmask(q)))for q in fields])
 assert sha(bin0/'train5')==sha(v5/'bin/train5')
def fit(i,g):
 tag=f'{i}_{g}';folder=root/'work'/tag;folder.mkdir(parents=True,exist_ok=True)
 inp=folder/'params';dst=folder/'out';done=folder/'ok.json'
 a,b,n=(0,10,30)if g==0 else(10,25,26)
 extra=f'i{i}_' if i>=100 else''
 keys=read(f'splits{extra}{g}');seen=cc.Counter();cuts=[]
 for q in keys:
  col=int(q['col']);j=int(q['field']);assert int(fields[col]['field'])==j
  if not enabled(i,fields[col])or seen[j]>=16:continue
  cuts.append((col,int(q['cut'])));seen[j]+=1
  if len(cuts)>=286:break
 assert len(cuts)>=6,(i,g,len(cuts))
 z=key(i,g);quota=(132,119)[g]
 params=[f'{z} {a} {b} {n} 212992 6 {quota} 0.85 8 1.65',str(len(cuts)),*[f'{x} {t}'for x,t in cuts],'4 4 0 0.92']
 put(inp,'\n'.join(params)+'\n')
 cmd=bin0/'train5';stamp=dict(exe=sha(cmd),params=sha(inp),teacher=sha(models/('teacher'+z)),data_size=(models/('data'+z)).stat().st_size)
 if done.exists():
  v=rd(done);assert v['id']==stamp and v['row']['model']==sha(bankname(i,g));return v['row']
 log('start',tag,name(i),len(cuts))
 u=run([cmd,inp,dst],root,'log/fit'+tag)
 rec=iter(dst.read_text().splitlines());typ,sweeps,mix,r,dev0,tr,nt=next(rec).split()
 assert int(typ)==4 and int(sweeps)==4 and float(mix)==0
 rules=[];bias=0
 for l in range(n):
  q=list(map(int,next(rec).split()));assert len(q)==78 and 0<=min(q[14:])<=max(q[14:])<=15
  tests=[[int(fields[c]['field']),y]for c,y in zip(q[2:14:2],q[3:14:2])]
  assert all(enabled(i,fields[c])for c in q[2:14:2])
  rules.append(dict(tests=tests,unit=q[0],weights=q[14:]));bias+=q[1]
 assert next(rec,None)==None
 data=dict(g=g,bias=bias,tables=rules)
 if i==31:assert data==rd(v5/'models'/f'Coverage{g}h.json')
 put(bankname(i,g),data)
 s=dict(mode=i,version=name(i),mask=mask(i),width=width(i),teacher='restricted'if i>=100 else'common',bank=g,fit=tr,all=nt,keys=len(cuts),dev_gain=dev0,model=sha(bankname(i,g)),cpu=u['cpu'],rss=u['kib'])
 put(done,dict(id=stamp,row=s));log('ready',tag,round(float(dev0),7),round(float(u['cpu']),1))
 return s
def runfit(ids0,workers=4):
 work=[(i,g)for i in ids0 for g in (0,1)]
 with cf.ThreadPoolExecutor(workers)as pool:r=list(pool.map(lambda v:fit(*v),work))
 return r
if __name__=='__main__':
 prepare()
 sel=[31,32,1,2,4,8,16,19,23,27,30,29,15,33,34,35]
 sel+=[i for i in range(1,33)if i not in sel]
 assert sorted(sel)==list(range(1,36))
 runfit(sel,2);log('completed main',len(sel))

