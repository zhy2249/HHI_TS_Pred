from registry import *
from pack import count,signal,payload
def dump(sel,folder):
 sig=ix(read('fields'),'field')
 lines=[]
 for i in sel:
  banks=entry(i);lines.append(f'{i} {len(banks)}')
  for a in banks:
   lines.append(f"{len(a['tables'])} {a['bias']}")
   for t in a['tables']:
    lines.append(' '.join([*(sig[str(v),]['col']+' '+str(k) for v,k in t['tests']),*[str(j*t['unit'])for j in t['weights']]]))
 put(folder,'\n'.join(lines)+'\n')
def one(k,sel,tag,where):
 a=root/where/k;a.mkdir(exist_ok=True,parents=True)
 if k in cat:
  cfg0=cases[k];f=s2/'traces'/k/'events.dat';obs=traces/k/'n1v5.dat'
  s=rd(f.parent/'ok.json');assert sha(f)==s['digest'] and s['trial']['src']==cfg0['sha256']
  assert sha(obs)==rd(obs.parent/'ok.json')['trace']
 else:
  cfg=k[4:];q=s1/'tests/native'/cfg/'Current';sig=rd(q/'ok.json')
  cfg0=dict(config=cfg,seq='RaceCrop',frames=sig['n'],qp=37,file=str(q/'v.bin'),sha256=sig['stream'])
  f=s2/'tests/native'/cfg/'trace/events.dat';obs=a/'n1v5.dat'
  if not obs.exists():
   run([bin0/'Observer','-b',cfg0['file'],'--SEIDecodedPictureHash=1'],a,'obs')
   assert (a/'obs.log').read_text().count('(OK)')==sig['n']
 raw=Path(cfg0['file']);assert sha(raw)==cfg0['sha256']
 src0=raw.read_bytes();ref=count(src0);out=a/'pack';w=a/'cost.csv';app0=bin0/'replay'
 identity=dict(program=sha(app0),events=sha(f),source=sha(raw),obs=sha(obs),score=sha(tag))
 ok=a/'pass.json'
 if ok.is_file():
  assert rd(ok)['id']==identity
  return
 u=run([app0,f,obs,out,w,tag],a,'rep')
 assert f"verified {cfg0['frames']} frames, {len(sel)+1} arms"in (a/'rep.log').read_text()
 records=[]
 for z,v in payload(src0,out,[255]+sel,int(cfg0['frames'])):
  i=z if z<255 else 0
  if not i:assert src0==v
  trial=signal(v,code(i))if i else v
  tot=count(trial);cost=tot-count(v);assert tot==ref+8*(len(trial)-len(src0))
  assert cost==(0 if not i else 48 if cfg0['config']=='RA'and (cfg0['seq']=='Johnny'or k not in cat)else 24)
  if i in refs and k in cat:
   assert signal(v,tags[i])==(er/'streams'/refs[i]/(k+'.bin')).read_bytes(),(k,i)
  if i:(a/f'{i}.bin').write_bytes(trial)
  if k in cat:
   q=cat[k];rate=int(q['fps'])/int(q['frames'])/1000
   record=dict(case=k,cfg=q['config'],seq=q['sequence'],qp=q['qp'],start=q['start'],frames=q['frames'],mode=i,method=name(i),code=hex(code(i)),bits=tot,ref_bits=ref,signal_bits=cost,delta_pct=100*(tot/ref-1),rate_kbps=tot*rate,anchor_kbps=ref*rate,y=q['y'],u=q['u'],v=q['v'],stream=hashlib.sha256(trial).hexdigest(),reference=q['source'])
   records.append(record)
 write(a/'points.csv',records)
 put(ok,dict(id=identity,frames=cfg0['frames'],cost=sha(w),peak=u['kib'],cpu=u['cpu']))
 out.unlink()
 log(k,len(sel),'OK')
def go(sel,where='replay',extra=''):
 f=meta/f'replay{extra}.weights';dump(sel,f)
 def jobs(i):
  for k in (ev+['cropLB','cropRA'])[i::4]:one(k,sel,f,where)
 with cf.ThreadPoolExecutor(4)as pool:list(pool.map(jobs,range(4)))
 pts=[];hours=[];audit=[]
 for k in ev:
  a=root/where/k;h=rd(a/'pass.json');assert sha(a/'cost.csv')==h['cost']and h['id']['score']==sha(f)
  for q in rows(a/'points.csv'):
   if int(q['mode']):assert sha(a/(q['mode']+'.bin'))==q['stream']
   pts.append(q)
  hours.extend(dict(case=k,cfg=cat[k]['config'],**t)for t in rows(a/'cost.csv'))
  audit.append(dict(case=k,frames=h['frames'],**h['id'],arm_count=len(sel)+1,control_match=' '.join(name(i)for i in sel if i in refs),inverse='verified',current='exact'))
 for k,x in [('points',pts),('cost',hours),('audit',audit)]:write(tables/f'{k}{extra}.csv',x)
if __name__=='__main__':go(list(range(1,31)))
