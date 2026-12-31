from common import *
sys.path.insert(0,str(E/'ledger'));import ts_results_ledger as led
models=root/'models'
def get(j,fl='T',mix=0):return rd(models/(fl+str(j)+'.json'))[mix]
def series(n,t,code,b):return dict(name=n,task=t,mode=code,b=b)
def format_file(trials,path):
 labels=[i['mode'] for i in trials];assert len(set(labels))==len(labels)
 allb={};labels=[]
 for t in trials:
  js=['-1']*14
  for j,x in t['b'].items():
   j=int(j); assert j in banks[t['task']] and x['bank']==j
   lines=['%d %d %d %d'%(len(x['tables']),x.get('num',1),x.get('den',1),x.get('prec',0))]
   for a in x['tables']:
    assert len(a['tests'])==6 and len(a['weights'])==64
    lines.append(' '.join(map(str,list(itertools.chain.from_iterable(a['tests']))+list(a['weights']))))
   d=(j,'\n'.join(lines))
   if d not in allb:allb[d]=len(allb)
   js[j]=str(allb[d])
  labels.append(str(1255 if t['mode']==255 else t['mode'])+' '+' '.join(js))
 put(path,f'{len(allb)} {len(labels)}\n'+'\n'.join(s for k,s in allb)+'\n'+'\n'.join(labels)+'\n')
def cost(t):return t.get('identity',0x7000+int(t['mode']))
def makepoint(t,k,v,saved,src):
 m=t['mode'];q=cat[k]
 data=signal(v,cost(t));bits=count(data);r=count(src)
 assert bits-count(v)==(48 if q['sequence']=='Johnny'and q['config']=='RA'else 24)
 p0=root/'streams'/t['name'];p0.mkdir(exist_ok=True,parents=True)
 if saved:(p0/(k+'.bin')).write_bytes(data)
 return dict(method=t['name'],task=t['task'],mode=m,code=hex(cost(t)),case=k,cfg=q['config'],title=q['sequence'],start=q['start'],frames=q['frames'],qp=q['qp'],bits=bits,ref_bits=r,header=bits-count(v),file_bytes=len(data),rate=bits*int(q['fps'])/1000/int(q['frames']),ref_rate=r*int(q['fps'])/1000/int(q['frames']),y=q['y'],u=q['u'],v=q['v'],delta_pct=100*(bits/r-1),digest=hashlib.sha256(data).hexdigest(),source=q['source'])
def replay(trials,name,save=True,cores=3):
 p=meta/(name+'.par');format_file(trials,p)
 code=sha(p);prog=sha(root/'bin/replay3');tree={(1255 if q['mode']==255 else q['mode']):q for q in trials};assert len(tree)==len(trials) and 255 not in tree
 log('begin',name,len(trials),code)
 def test(k,num):
  d=root/'work'/name/k;f=d/'streams.dat';q=cat[k]
  ev=event(k);inp=cache(k)/'fields.dat';done=d/'done.json';obs=rd(cache(k)/'ok.json')
  source=base(k).read_bytes()
  if done.exists():
   stamp=rd(done)
   if stamp['code']==code and stamp['prog']==prog and (not save or stamp.get('save')):
    return rows(d/'points.csv')
  assert sha(ev)==obs['trace'] and sha(inp)==obs['data']
  met=run([root/'bin/replay3',ev,inp,p,f,d/'cost.csv'],d,'run',num)
  assert (d/'run.log').read_text().strip()==f"{q['frames']} {len(trials)} {obs['records']}"
  rr=[]
  for m,v in payload(source,f,[255]+list(tree),int(q['frames'])):
   if m==255:assert v==source
   else:rr.append(makepoint(tree[m],k,v,save,source))
  write(d/'points.csv',rr);put(done,dict(prog=prog,code=code,reference=q['source'],match='full',inverse=len(rr),save=save,**met))
  f.unlink();cold(inp);cold(ev);return rr
 def lane(i):return sum((test(k,i*2) for k in list(cat)[i::cores]),[])
 with cf.ThreadPoolExecutor(cores)as th:allv=sum(th.map(lane,range(cores)),[])
 assert len(allv)==16*len(tree)
 write(tables/(name+'_points.csv'),allv)
 log('end',name)
 return allv
ref0=[q for q in rows(E/'tables/points.csv')if q['method'] in ['R0_G3_N'+str(t)for t in banks]]
def bases():
 base0=[]
 for k,d in cat.items():
  r=int(next(a['ref_bits']for a in ref0 if a['case']==k))
  assert r==count(base(k).read_bytes())
  base0.append(dict(method='Current',task=0,mode=0,code='0x0',case=k,cfg=d['config'],title=d['sequence'],start=d['start'],frames=d['frames'],qp=d['qp'],bits=r,ref_bits=r,header=0,file_bytes=base(k).stat().st_size,rate=r*int(d['fps'])/1000/int(d['frames']),ref_rate=r*int(d['fps'])/1000/int(d['frames']),y=d['y'],u=d['u'],v=d['v'],delta_pct=0,digest=d['source'],source=d['source']))
 for q in ref0:
  k=q['case'];v=baseline(q['task'],k)
  assert sha(v)==q['digest'] and count(v.read_bytes())==int(q['bits']) and q['source']==cat[k]['source']
  base0.append({t:q[t]if t in q else dict(file_bytes=v.stat().st_size,header=q['header_bits'],mode=q['profile']if'profile'in q else q['code'])[t]for t in base0[0]})
 return base0
metrics=['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']
def report(name,points,comparisons=None,brief=True):
 base0=bases();idx=uniq(points+base0,'method','cfg','title','qp')
 if not comparisons:
  joint=set((q['method'],str(q['task']))for q in points)
  comparisons=[(a,b)for a,t in sorted(joint)for b in ('Current','R0_G3_N'+t)]
 comparisons+= [('R0_G3_N'+str(t),'Current')for t in banks]
 avg=[];per=[];qp=[]
 for a,b in dict.fromkeys(comparisons):
  for c in ('LB','RA'):
   ss=[];wins=0
   for seq in ('BQMall','Johnny'):
    z=[];ds=[]
    for q in ('22','27','32','37'):
     x,y=[idx[k,c,seq,q]for k in (a,b)]
     assert x['source']==y['source']and x['case']==y['case']
     w=dict(qp=int(q),status='measured',test_record_status='pass',anchor_record_status='pass',test_rate_kbps=float(x['rate']),anchor_rate_kbps=float(y['rate']))
     for v in 'yuv':
      assert float(x[v])==float(y[v])
      w['test_psnr_'+v+'_db']=w['anchor_psnr_'+v+'_db']=float(x[v])
     ds.append(100*(int(x['bits'])/int(y['bits'])-1));z.append(w)
     qp.append(dict(method=a,ref=b,cfg=c,title=seq,case=x['case'],delta=ds[-1],**w))
    res=led.sequence_result(z);assert res['status']=='complete' and not res['imputed_points']
    wins+=sum(t<0 for t in ds)
    ss.append({k:res[k] for k in metrics})
    per.append(dict(method=a,ref=b,cfg=c,title=seq,**ss[-1]))
   avg.append(dict(method=a,ref=b,cfg=c,**{k:stats.mean([s[k]for s in ss])for k in metrics},BQMall=ss[0][metrics[-1]],Johnny=ss[1][metrics[-1]],wins=wins))
  if brief:print(a,b,*[round(q['bd_611_pct'],5)for q in avg[-2:]],flush=True)
 write(tables/'base.csv',base0)
 for suff,v in [('summary',avg),('curves',per),('qp',qp)]:write(tables/(name+'_'+suff+'.csv'),v)
 return avg
if __name__=='__main__':
 ts=[int(x)for x in sys.argv[1:]]or list(banks)
 turns=[series(f'T{z}N{t}',t,100*z+t,{j:get(j,'T',z)for j in banks[t]})for z in range(3)for t in ts]
 report('pre',replay(turns,'pre',False))

