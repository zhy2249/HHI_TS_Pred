from post import *
import native
import random
rel2=extra/'bin/release';app=rel2/'DecoderApp'
def native0():
 info['X7']=post0
 native.rel=rel2;native.dec=app;native.proj=extra
 def work(c):
  return native.verify('X7',rel2/'EncoderApp',c,2 if c=='LB'else 4)
 with cf.ThreadPoolExecutor(2) as th:v=list(th.map(work,['LB','RA']))
 write(tables/'x7_native.csv',v)
def run2():
 pv=idx(get('x7_points'),'case')
 def read(k,u,rr,j,core):
  anchor0=u=='Current';dec0=anchor if anchor0 else app
  q=pv[k,];check=q['window']=='hold';path=plus/'test'/k;tag=f'{rr}-{j}'
  if u=='X7':
   src=plus/'data'/k/'211.bin';payload0=q['digest'];sps=post0['sps']
  else:
   src=file(u,k);payload0=p0[u,k]['digest'];sps=''if anchor0 else info[u]['sps']
  assert sha(src)==payload0
  stamp=path/(tag+'.ok')
  if stamp.exists():
   r=rd(stamp)
   assert r['method']==u and r['app']==appid(dec0)and r['stream']==payload0 and r['log']==sha(path/(tag+'.log'))
   return r
  s=run([dec0,'-b',src,'--SEIDecodedPictureHash=1'],path,tag,core)
  md=paths(k)[-1]if check else cases[k]['md5']
  lg=path/(tag+'.log');txt=lg.read_text()
  assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',txt)==md
  if sps:assert 'identity='+sps in txt
  v=dict(window=q['window'],cfg=q['cfg'],case=k,id=u if u=='X7'else idstr(u),method=u,round=rr,order=j,core=core,stream=payload0,log=sha(lg),app=appid(dec0),verified=len(md),**s)
  put(stamp,v);return v
 def holdlane(i):return [read(k[0],'X7',-1,0,2*i) for k in list(hold)[i::4]]
 with cf.ThreadPoolExecutor(4)as th:hv=sum(th.map(holdlane,range(4)),[])
 write(tables/'x7_check.csv',hv);log('verified supplement',len(hv))
 sets={r['case']:int(r['core'])for r in get('order')}
 def lane(i):
  out=[]
  for j,k in enumerate(cat):
   if sets[k]!=i:continue
   deck=['X7',f0,'X3'];random.Random(1401+j).shuffle(deck);deck=['Current']+deck+['Current']
   for nr,srcs in enumerate([['Current','X7'],deck,deck[::-1]]):
    for jj,u in enumerate(srcs):out.append(read(k,u,nr,jj,i))
  log('cpu',i,len(out));return out
 with cf.ThreadPoolExecutor(6)as th:raw=sum(th.map(lane,range(0,12,2)),[])
 assert len(raw)==192;write(tables/'x7_cpu.csv',raw)
 result=[];points=[]
 def med(k,u,rr):
  v=[float(r['cpu'])for r in raw if r['case']==k and r['method']==u and r['round'] and (not rr or r['round']==rr)]
  assert len(v)==(2 if not rr else 1)*(1+(u=='Current'));return stats.median(v)
 for c in cfgs:
  ks0=[k for k in cat if cat[k]['config']==c]
  def total(u,rr=0):return sum(med(k,u,rr)for k in ks0)
  for u in ('X7',f0,'X3'):
   t=u if u=='X7'else idstr(u)
   z=[dict(id=t,cfg=c,case=k,core=sets[k],seconds=med(k,u,0),anchor=med(k,'Current',0),pct=100*med(k,u,0)/med(k,'Current',0))for k in ks0]
   v=max(z,key=lambda q:q['pct']);points+=z
   result.append(dict(id=t,cfg=c,ratio=100*total(u)/total('Current'),time=total(u),ref=total('Current'),first=100*total(u,1)/total('Current',1),second=100*total(u,2)/total('Current',2),worst=v['case'],peak=v['pct']))
 write(tables/'x7_time.csv',result);write(tables/'x7_elapsed.csv',points)
if __name__=='__main__':native0();run2()
