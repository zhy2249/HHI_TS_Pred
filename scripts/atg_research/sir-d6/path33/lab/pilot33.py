from build33 import *
from charge21 import source
from ctc30 import run_log,cf
from statistics import median
ids=['30','62','35','66']
def order(n):
 start=[0];i=1
 while len(start)<n:
  start.append(i)
  if len(start)<n:start.append(n-i)
  i+=1
 assert sorted(start)==list(range(n))
 return start
def measure(tag,label,modes,only=False):
 base=work33/tag;base.mkdir(exist_ok=True,parents=True)
 expected={v['i']:v for v in tab30('pre')if v['label']==label}
 assert modes[0]=='original'
 apps={m:app(label,m)if m!='original'else work30/label/('Read'+label) for m in modes}
 seq=order(len(modes));n=len(seq)
 def lane(cfg,core):
  data=[]
  for i in ids:
   a=co[i]
   if a['cfg']!=cfg:continue
   assert a['part']=='select'
   f=work30/'dev'/i.zfill(3)/(label+'.bin');r=expected[i];truth=source[a['source']]['md5']
   assert sha(f)==r['stream']and sha(apps['original'])==r['app']
   for cycle in range(n+1):
    sel=modes if cycle==0 else [modes[(cycle-1+j)%n]for j in seq]
    if cfg=='RA':sel=sel[::-1]
    for pos,mode in enumerate(sel):
     name=base/f'{i}-{mode}-{cycle}.log';key=name.with_suffix('.json')
     meta=dict(i=i,label=label,mode=mode,cfg=cfg,qp=a['qp'],seq=a['seq'],core=core,frames=a['frames'],app=sha(apps[mode]),stream=r['stream'],cycle=cycle,pos=pos)
     if key.is_file():
      v=json.loads(key.read_text());assert all(v[k]==z for k,z in meta.items())and v['log']==sha(name)
     else:
      assert not only
      u=run_log(['taskset','-c',str(core),apps[mode],'-b',f,'--SEIDecodedPictureHash=1'],root,name)
      v=dict(**meta,**u,log=sha(name))
     txt=name.read_text(errors='replace');md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',txt)
     assert md==truth and len(md)==int(a['frames'])and 'SIR-D6-30-R1 mode='+label in txt
     v['checked']=len(md)
     if not key.exists():put(key,json.dumps(v))
     data.append(v)
    print(i,cycle,*[v['mode']+'='+str(round(v['cpu'],4))for v in data[-n:]],flush=True)
  return data
 with cf.ThreadPoolExecutor(2)as pool:
  jobs=[pool.submit(lane,c,k)for c,k in [('LB',2),('RA',6)]]
  full=sum([j.result()for j in jobs],[])
 assert len(full)==len(ids)*n*(n+1)
 if only:assert tab33(tag+'_time')==[{a:str(b)for a,b in z.items()}for z in full]
 else:save33(tag+'_time',full)
def report33(tag,save=True):
 x=tab33(tag+'_time')
 modes=list(by(x,lambda t:t['mode']));n=len(modes)
 assert modes[0]=='original'and len(x)==len(ids)*n*(n+1)
 points=[];results=[]
 for i in ids:
  p=by([v for v in x if v['i']==i and v['cycle']!='0'],lambda z:z['mode'])
  for m in modes:
   assert sorted(int(z['pos'])for z in p[m])==list(range(n))
   sec=lambda k,j=0:median(float(a['cpu'])for a in p[k]if int(a['cycle'])!=j)
   ratio=lambda j:100*sec(m,j)/sec('original',j)
   win=sum(float(u['cpu'])<float(v['cpu'])for u,v in zip(p[m],p['original'])if u['cycle']==v['cycle'])
   pt={k:p[m][0][k]for k in ['label','i','cfg','qp','seq','frames','mode']}
   points.append(dict(**pt,seconds=sec(m),relative=ratio(0),wins=win,**{f'drop{j}':ratio(j)for j in range(1,n+1)}))
 for cfg in ('LB','RA','all'):
  for m in modes:
   u=[q for q in points if cfg in ('all',q['cfg'])and q['mode']==m]
   values=[mean(a[f'drop{k}']for a in u)for k in range(1,n+1)]
   results.append(dict(label=u[0]['label'],mode=m,cfg=cfg,time=mean(a['relative']for a in u),lo=min(values),hi=max(values),wins=sum(a['wins']for a in u),pairs=len(u)*n))
 for name,v in [('points',points),('roll',results)]:
  f=tag+'_'+name
  if save:save33(f,v)
  else:assert tab33(f)==[{k:str(t)for k,t in r.items()}for r in v]
 return results
if __name__=='__main__':
 tag=sys.argv[1];measure(tag,sys.argv[2],sys.argv[3:]);z=report33(tag)
 for r in z:
  if r['cfg']=='all':print(r['mode'],round(r['time'],4),round(r['lo'],4),round(r['hi'],4),r['wins'])

