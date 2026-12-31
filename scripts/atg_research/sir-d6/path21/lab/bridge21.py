from twentyone import *
from statistics import median
def test(label):
 from ctc18 import run_log,verifylog
 h=work21/'bridge'/label;h.mkdir(parents=True,exist_ok=True)
 exe={'Wave18':work18/'Read18Wave18',label:work21/('Read'+label)}
 apps={k:sha(v)for k,v in exe.items()}
 rows=[]
 for r in tab18('precheck'):
  if r['label']!='Wave18':continue
  i=r['i'];b=co[i]
  assert b['part']=='select'
  d=work18/'dev'/i.zfill(3);z=d/'Wave18.bin';lg=d/'Wave18.log'
  assert r['stream']==sha(z)and r['log']==sha(lg)
  md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',lg.read_text())
  assert len(md)==int(r['frames'])
  core=2
  for cycle in range(7):
   for j,k in enumerate(list(exe)[::(-1 if cycle%2 else 1)]):
    name=h/f'{i}_{cycle}_{k}.log';rec=name.with_suffix('.json')
    if rec.is_file():
     v=json.loads(rec.read_text());assert v['app']==apps[k] and v['stream']==r['stream']and v['log']==sha(name)
     verifylog(name,md,'Wave18')
    else:
     a=run_log(['taskset','-c',str(core),exe[k],'-b',z,'--SEIDecodedPictureHash=1'],root,name)
     v=dict(i=i,cycle=cycle,order=j,label=k,core=core,cfg=r['cfg'],qp=r['qp'],seq=r['seq'],stream=r['stream'],app=apps[k],**a,**verifylog(name,md,'Wave18'))
     put(rec,json.dumps(v)+'\n')
    rows.append(v)
  print(i,len(rows),flush=True)
 save21(label+'_native',rows);review(label)
def review(label,save=True):
 a=tab21(label+'_native')
 assert len(a)==112
 summary=[]
 for i,v in by(a,lambda r:r['i']).items():
  x,y=[[float(r['cpu'])for r in v if r['label']==z and r['cycle']!='0']for z in ['Wave18',label]]
  assert len(x)==len(y)==6
  remove=[100*median(y[:j]+y[j+1:])/median(x[:j]+x[j+1:])for j in range(6)]
  assert all(sum(int(r['order'])for r in v if r['label']==z and r['cycle']!='0')==3 for z in ['Wave18',label])
  summary.append(dict(i=i,seq=v[0]['seq'],cfg=v[0]['cfg'],qp=v[0]['qp'],base=median(x),test=median(y),ratio=100*median(y)/median(x),faster=sum(g<h for g,h in zip(y,x)),low=min(remove),high=max(remove)))
 if save:save21(label+'_points',summary)
 else:assert tab21(label+'_points')==[{a:str(b)for a,b in r.items()}for r in summary]
 for cfg in ('LB','RA','all'):
  u=[x for x in summary if cfg in (x['cfg'],'all')]
  print(cfg,len(u),mean(r['ratio']for r in u),sum(r['faster']for r in u),mean(r['high']for r in u))
if __name__=='__main__':test(sys.argv[1])
