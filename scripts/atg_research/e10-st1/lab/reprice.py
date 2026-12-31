from core import *
from streams import nal,typ,escape,count,rewrite
from tempfile import TemporaryDirectory
cases=rd(meta/'inputs.json')
def tag(h,f):
 return 0xcf00+h if f<0 else 0xd800+32*h+f
def identity(h,f):
 return codes[h]+(''if f==-1 else '_'+('split01'if f==20 else 'f%02d'%f))
def signal(data,version):
 out=bytearray();n=0
 for pre,u in nal(data):
    if typ(u)==17:
        n+=1;head=u[:1+(u[0]&1)]
        raw=u[len(head):].replace(b'\0\0\3',b'\0\0');x=int.from_bytes(raw,'big')
        k=(x&-x).bit_length()-1
        assert 0<=k<8 and not ((x>>(k+1))&1)
        x=(((x>>(k+2))<<25)|(1<<24)|(1<<16)|version)*2+1
        u=head+escape((x<<k).to_bytes(len(raw)+3,'big'))
    out+=pre+u
 assert n>=1
 return bytes(out)
def score(k,plan):
 t=cases[k];role=t['role'];cfg=t['config'];base=root/'traces'/k
 assert role in ('dev','test')and sha(base/'events.dat')==rd(base/'ok.json')['digest'] and sha(t['file'])==t['sha256']
 raw=Path(t['file']).read_bytes();refbits=count(raw)
 dest=root/'replay'/role/k
 dest.mkdir(parents=True,exist_ok=True)
 ins=dest/'plan.txt';put(ins,''.join(f'{h} {f}\n'for h,f in plan))
 sig={n:sha(p)for n,p in [('model',meta/'before_screen.sha256'),('pricer',root/'bin/price'),('flags',ins),('source',Path(t['file'])),('trace',base/'events.dat')]}
 if (dest/'ok.json').is_file():
  assert rd(dest/'ok.json')['sig']==sig
  return rows(dest/'summary.csv')
 with TemporaryDirectory(dir=dest)as tmp:
  stage=Path(tmp)
  usage=run([root/'bin/price',base/'events.dat',stage,ins,root/'models'],dest)
  org=stage/'0_-1';n=int(t['frames'])
  assert len(list(org.glob('*.rbsp')))==n
  baseline,delta=rewrite(raw,org,org,n)
  assert baseline==raw and not any(delta)
  records=[];agg=cc.defaultdict(list)
  for v in rows(stage/'family.csv'):agg[int(v['module']),int(v['target'])].append(v)
  for h,f in plan[1:]:
    loc=stage/(str(h)+'_'+str(f));label=identity(h,f);code=tag(h,f)
    bits,vec=rewrite(raw,org,loc,n)
    stamped=signal(bits,code);used=count(stamped)
    if role=='test':(dest/(label+'.bin')).write_bytes(stamped)
    col=agg[h,f]
    assert len(col)==20
    sums={nm:sum(int(v[nm])for v in col)for nm in ('regular','applied','row_changes','changed_at_ref_width','table_reads')}
    assert all(not int(x['row_changes'])for x in col if f>=0 and (int(x['family'])not in ([0,1]if f==20 else [f])))
    records.append(dict(case=k,role=role,cfg=cfg,seq=t['seq'],qp=int(t['qp']),frames=n,method=label,source=codes[h],group=h,scope=f,sps=hex(code),
      bytes=len(stamped),ref_bits=refbits,bits=used,saving=100*(refbits-used)/refbits,signal=used-count(bits),vcl_save=sum(vec),**sums,stream=hashlib.sha256(stamped).hexdigest(),ref=t['sha256']))
  write(dest/'summary.csv',records);shutil.copy(stage/'family.csv',dest/'family.csv')
 put(dest/'ok.json',dict(sig=sig,bytes=len(raw),points=len(records),runtime=usage,current_exact=True,sha=sha(dest/'summary.csv')))
 log(role,k,len(records),'Current bytes',len(raw),'ok',round(usage['cpu'],2))
 return rows(dest/'summary.csv')
def combos(cfg):
 selected=rd(meta/'selection.json')['chosen'][cfg]
 return [(0,-1)]+[(i,-1)for i in range(1,13)]+[tuple(j)for j in selected]
def select():
 dev=[k for k,v in cases.items()if v['role']=='dev'];assert len(dev)==7
 plan=[(0,-1)]+[(h,f)for h in range(1,13)for f in [-1,*range(2,21)]]
 vals=[]
 for k in dev:vals+=score(k,plan)
 write(tables/'dev_points.csv',vals)
 ranks=[];chosen={}
 for cfg in ('LB','RA'):
  pool=[]
  for h,f in plan[1:]:
   if f<0:continue
   data=[r for r in vals if r['cfg']==cfg and int(r['group'])==h and int(r['scope'])==f]
   assert len(data)==(4 if cfg=='LB'else 3)
   av=stats.mean(float(r['saving'])for r in data)
   votes=sum(float(r['saving'])>0 for r in data)
   low=min(stats.mean(float(r['saving'])for r in data if r['seq']==t)for t in set(r['seq']for r in data))
   ok=low>0 and votes>=len(data)-1
   pool.append(dict(cfg=cfg,group=h,source=codes[h],scope=f,method=identity(h,f),points=len(data),positive=votes,worst_title=low,avg=av,stable=int(ok),selected=0))
  pool.sort(key=lambda q:(-q['stable'],-q['avg'],-q['worst_title'],q['group'],q['scope']))
  assert pool[5]['avg']>0
  chosen[cfg]=[]
  for i,r in enumerate(pool):
   if i<6:
    r['selected']=1;chosen[cfg].append([r['group'],r['scope']]);log(cfg,r['method'],round(r['avg'],5),r['positive'],round(r['worst_title'],5))
   r['rank']=i+1
  ranks+=pool
 write(tables/'dev_rank.csv',ranks)
 record=dict(chosen=chosen,ranking=sha(tables/'dev_rank.csv'),plan=sha(root/'plan.md'),weights={str(h):sha(root/'models'/f'{h}.txt') for h in range(1,12)},data=sha(tables/'dev_points.csv'),policy='positive on each title, >=n-1 positive, mean descending, worst title descending, IDs ascending')
 out=meta/'selection.json'
 if out.exists():assert rd(out)==record
 else:put(out,record)
 log('FROZEN',sha(out))
def verify_test():
 hold=rd(meta/'selection.json');assert all(sha(root/'models'/(k+'.txt'))==v for k,v in hold['weights'].items())
 assert sha(root/'plan.md')==hold['plan']
 allpts=[]
 for k,t in cases.items():
  if t['role']=='test':allpts+=score(k,combos(t['config']))
 assert len(allpts)==288
 write(tables/'replay.csv',allpts)
 log('tests complete',len(allpts))
if __name__=='__main__':
 if sys.argv[1]=='dev':select()
 elif sys.argv[1]=='test':verify_test()
