from play import *
import play as actor,rate
from train import trainplans
# Post-hoc 2x2 decomposition. Same address identities, zero/nonzero gates and per-event reads.
factors=('on','abs','sign','both')
def configs():
 todo=[];defs=[];manifest=[]
 for section,tag,s in [('M30','K06','S05'),('M34','K10','S09')]:
  for factor in factors:
   name=section+'_'+factor
   seed='seed_'+name
   zs=[]
   for j,(i,m,step,zero,w0)in enumerate(unitlist(tag)):
    v=[int(k!=0)*(abs(k) if factor in ('both','abs') else 1)*(-1 if k<0 and factor in ('both','sign')else 1)for k in m]
    assert [k!=0 for k in v]==[k!=0 for k in m]
    zs.append(str(i)+' '+' '.join(map(str,v))+' 1 0'+' 0'*64+'\n')
   put(models/seed,str(len(zs))+'\n'+''.join(zs))
   todo.append((name,1,1,1,len(zs),0,'fast',140,seed))
   defs.append(dict(budget=section,cell=name,zero_gate=tag,direction=factor in ('sign','both'),magnitude=factor in ('abs','both'),n=len(zs),data='BVI only',trial='diagnostic'))
 write(tables/'factor_spec.csv',defs)
 return todo
def execute():
 todo=configs();trainplans(todo,'factor')
 r0=(meta/'final.list').read_text();labels=[k.split()[0]for k in r0.splitlines()]
 z=[];i=0
 for name,*args in todo:
  s0='S05'if name.startswith('M30')else'S09'
  r0+=name+' 3 1 models/'+name+'\n'
  labels.append(name)
  for part in ('ALL','minus1','2','3','4'):
   active=[s0 if part=='ALL'else'base0']+[name if part in ('ALL','minus1',str(t+1))else'base1'for t in range(1,4)]
   h=[labels.index(k)*4+t for t,k in enumerate(active)]
   i+=1;z.append(dict(id=str(500+i),family=name,name=name+'-'+part,part=part,role='diagnostic',scope='0',units=' '.join(map(str,h)),sps=f'0x{0xE700+i:04X}',parent='',tables=len(unitlist(name))+(len(unitlist(s0))if part=='ALL'else 0),weight_B=0))
 write(tables/'factor_modes.csv',z);put(meta/'diagnostic'/'final.list',r0.replace(' models/',' '+str(models)+'/'))
 actor.meta=meta/'diagnostic'
 shutil.copyfile(meta/'legacy.list',actor.meta/'legacy.list')
 # No production mode is overwritten. Diagnostic streams are ephemeral and hashed.
 actor.path=lambda k:root/'diag'/k
 actor.usecases=lambda k:z
 actor.keep=lambda q,k:False
 def lane(j):return sum((actor.play(k,6+2*j)for k in list(tests)[j::2]),[])
 with cf.ThreadPoolExecutor(2)as th:points=sum(th.map(lane,range(2)),[])
 write(tables/'factor_points.csv',points)
 main=idx(get('points'),'case','name')
 for q in points:
  baseline=q['name'].split('_')[0]+'-'+q['name'].split('-')[1]
  base0=main[q['case'],aliases[baseline]]
  assert all(int(base0[k])==int(q[k])for k in ('s','q','h','b','peak'))
def summarize():
 d=idx(get('points')+get('factor_points'),'name','case');cs=cc.defaultdict(list)
 for k,r in tests.items():
  d['Current',k]=dict(d['R-ALL',k],bits=r['ref_bits'],rate=r['ref_rate'])
  cs[r['window'],r['cfg'],r['seq']].append(k)
 out=[];cc0=[]
 for label in ('M30','M34'):
  for factor in factors:
   for part in ('ALL','minus1','2','3','4'):
    u=label+'_'+factor+'-'+part
    refs=['Current',aliases[label+'-'+part],label+'_both-'+part,label+'_on-'+part]
    for b in dict.fromkeys(refs):
     for w,c in itertools.product(sets,cfgs):
      rr=[];base0=dict(pair=label,factor=factor,part=part,trial=u,ref=b,window=w,cfg=c)
      for topic,ks in cs.items():
       if topic[:2]!=(w,c):continue
       pts=[]
       for k in ks:
        z=dict(qp=int(tests[k]['qp']),status='measured',test_record_status='pass',anchor_record_status='pass')
        for role,tag in [('test',u),('anchor',b)]:
         x=d[tag,k]
         z[role+'_rate_kbps']=float(x['rate'])
         for a in 'yuv':z[role+'_psnr_'+a+'_db']=float(x[a])
        pts.append(z)
       y=rate.led.sequence_result(pts);assert y['status']=='complete'and not y['imputed_points']
       r=dict(**base0,seq=topic[2],**{a:y[a]for a in rate.led.BD});cc0.append(r);rr.append(r)
      assert len(rr)==2;out.append(dict(**base0,**{a:stats.mean(q[a]for q in rr)for a in rate.led.BD}))
 write(tables/'factor_direct.csv',out);write(tables/'factor_curves.csv',cc0)
 print('pairs',len(out),len(cc0))
if __name__=='__main__':
 if 'run'in sys.argv:execute()
 summarize()
