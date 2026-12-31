from scope import *
from pack import count,signal,payload
def rep(k,folder=None):
 a=root/'replay'/k; a.mkdir(parents=True,exist_ok=True)
 if folder:
  cfg=k[4:];q=s1/'tests/native'/cfg/'Current';r=rd(q/'ok.json')
  cfg0=dict(config=cfg,seq='RaceCrop',frames=r['n'],qp=37,file=str(q/'v.bin'),sha256=r['stream'])
  f=s2/'tests/native'/cfg/'trace/events.dat';obs=folder/'n1.dat'
 else:
  cfg0=cases[k];f=s2/'traces'/k/'events.dat';obs=traces/k/'split.dat'
  s=rd(f.parent/'ok.json')
  assert sha(f)==s['digest']and s['trial']['src']==cfg0['sha256']
  assert sha(obs)==rd(obs.parent/'ok.json')['digest']
 app=root/'bin/replay';inp=Path(cfg0['file']);assert sha(inp)==cfg0['sha256']
 tag=dict(program=sha(app),source=sha(inp),events=sha(f),trace=sha(obs),models=sha(cm/'N1Models.inl'))
 stamp=a/'ok.json';work=a/'work.csv';p0=a/'points.csv'
 if stamp.exists():
  s=rd(stamp);assert s['id']==tag and sha(work)==s['work']and sha(p0)==s['points']
  return
 frag=a/'pack.dat';u=run([app,f,obs,frag,work],a,'replay')
 assert f"verified {cfg0['frames']} frames, 101 arms"in(a/'replay.log').read_text()
 src=inp.read_bytes();ref=count(src);records=[]
 for j,raw in payload(src,frag,[255]+modes,int(cfg0['frames'])):
  i=0 if j==255 else j
  if i==0:assert src==raw
  dst=signal(raw,uid(i)) if i else raw
  tot=count(dst);cost=tot-count(raw);assert tot==ref+8*(len(dst)-len(src))
  assert cost==(0 if not i else 48 if cfg0['config']=='RA'and (cfg0['seq']=='Johnny'or folder)else 24)
  if not folder and i in (620,630,640):
   old_id={620:63,630:43,640:35}[i]
   assert signal(raw,0x9100+old_id)==(v3/'replay'/k/f'{old_id}.bin').read_bytes()
  if i:(a/f'{i}.bin').write_bytes(dst)
  t=dict(case=k,cfg=cfg0['config'],seq=cfg0['seq'],qp=cfg0['qp'],start=cfg0.get('start',0),frames=cfg0['frames'],mode=i,variant=families[kind(i)]if i else'Current',background=sets[base(i)]if i else'Current',mask=mask(i),method=prof(i),code=hex(uid(i)),bits=tot,ref_bits=ref,signal_bits=cost,delta_pct=100*(tot/ref-1),stream=hashlib.sha256(dst).hexdigest(),reference=cfg0['sha256'])
  if not folder:
   x=cat[k];scale=int(x['fps'])/int(x['frames'])/1000
   t.update(rate_kbps=tot*scale,anchor_kbps=ref*scale,y=x['y'],u=x['u'],v=x['v'])
   assert int(t['start'])==int(x['start'])
  records.append(t)
 write(p0,records);put(stamp,dict(id=tag,points=sha(p0),work=sha(work),availability=sha(a/'availability.csv'),**u));frag.unlink()
 log('replay',k,len(records),u['kib'],round(u['cpu'],1))
def collect():
 with cf.ThreadPoolExecutor(4)as pool:list(pool.map(rep,cat))
 a=[];b=[];v=[];detail=[];prev=ix(rows(v3/'tables/test_trace.csv'),'case','kind')
 for k in cat:
  folder=root/'replay'/k;r=rd(folder/'ok.json')
  a+=rows(folder/'points.csv')
  assert sha(folder/'availability.csv')==r['availability']
  detail+=[dict(case=k,cfg=cat[k]['config'],**t)for t in rows(folder/'availability.csv')]
  for t in rows(folder/'work.csv'):
   assert t['regular']==prev[k,t['kind']]['events']
   b.append(dict(case=k,cfg=cat[k]['config'],mode=t.pop('mask'),**t))
  v.append(dict(case=k,**r['id'],work=r['work'],points=r['points'],frames=cat[k]['frames'],arms=101,inverse='pass',current='exact'))
 assert len(a)==1616 and len(b)==6464
 write(tables/'sources_work.csv',detail);write(tables/'points.csv',a);write(tables/'costs.csv',b);write(tables/'audit.csv',v)
if __name__=='__main__':collect()
