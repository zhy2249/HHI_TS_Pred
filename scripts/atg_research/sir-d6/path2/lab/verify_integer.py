from common import *
from batch import byhash,cf
from pack import signal,payload,count
codes={65535:'Current',567:'567',0xd5a4:'A4',0xd614:'S4_4',0xd618:'S4_8',0xd624:'S6_4',0xd628:'S6_8',0xd634:'Mix_4',0xd638:'Flux_8',0xd648:'Mix_8'}
reference={(r['i'],r['code']+'_'+r['prec']):r['digest']for r in take('locked_check')}
legacy={r['i']:r for r in load('transfer_points_check')}
def step(i):
 m=co[i];assert m['part']=='check';u=byhash[m['source']];f=Path(u['file']);assert u['role']=='bvi'and 'BVI-DVC'in f.parts and f.suffix=='.bin' and sha(f)==m['source']and u['seq']==m['seq']
 stem=wk/'bits'/('%03d'%int(i));tag=stem.with_suffix('.ok');fp=stem.with_suffix('.pack')
 stamp=dict(exe=sha(wk/'integer'),a4=sha(stem.with_suffix('.a4')),src=m['source'],lock=sha(dist/'frozen.json'))
 if tag.exists():
  r=json.loads(tag.read_text())
  if r['stamp']==stamp and r['csv']==sha(stem.with_suffix('.csv')):return r['rows']
 if not (i=='8'and fp.is_file()and stem.with_suffix('.csv').is_file()):
  with stem.with_suffix('.log').open('w')as h:subprocess.run([wk/'integer',i],stderr=h,stdout=h,cwd=root,check=True)
 clear=f.read_bytes();den=len(clear)*8;assert den==int(m['bits'])
 points=read(stem.with_suffix('.csv'));rows=[]
 for r,(id,content) in zip(points,payload(clear,fp,list(codes),int(m['frames'])),strict=True):
  assert id==int(r['id'])and int(r['frames'])==int(m['frames'])and int(r['n'])==int(m['regular'])+int(m['ep'])
  name=codes[id];cost=float(r['nominal'])
  if name=='Current':
   assert content==clear
   raw=cost;enc=content
  else:enc=signal(content,0xB13E if id==567 else id)
  if name=='567':
   parent=cost;parentbits=8*len(enc)
   assert abs(100*(raw-parent)/den-float(legacy[i]['baseline']))<1e-6
  if name not in ('Current','567','A4'):assert r['digest']==reference[i,name]
  extra=0. if name=='Current' else 100*(parent-cost)/den
  gain=0. if name=='Current' else 100*(parentbits-8*len(enc))/den
  rate=100*(den-8*len(enc))/den
  assert 100*(count(clear)-count(enc))/den==rate
  rows.append(dict(i=i,seq=m['seq'],cfg=m['cfg'],qp=m['qp'],frames=m['frames'],label=name,identity='none'if name=='Current'else hex(0xB13E if id==567 else id),events=r['n'],nominal=cost,extra=extra,actual=gain,total=rate,payload=r['payload'],bits=8*len(enc),no_sei=count(enc),added=8*(len(enc)-len(content)),digest=hashlib.sha256(enc).hexdigest()))
 assert len(rows)==10 and rows[0]['digest']==m['source']
 put(tag,json.dumps(dict(stamp=stamp,rows=rows,csv=sha(stem.with_suffix('.csv')))))
 fp.unlink()
 return rows
def aggregate(rows):
 z=report(rows,['extra','actual','total'],['label'])
 for r in z:
  v=[t for t in rows if t['cfg']==r['cfg']and t['label']==r['label']]
  r.update(positive=sum(float(t['actual'])>0 for t in v),lo=min(float(t['actual'])for t in v),hi=max(float(t['actual'])for t in v),maxdrift=max(abs(float(t['extra'])-float(t['actual']))for t in v))
 export('arithmetic_totals',z)
 for name,c in by(z,lambda v:v['label']).items():print(name,' '.join(f"{v['cfg']} {v['actual']:+.5f} {v['total']:+.5f} {v['positive']}/{v['n']}"for v in c))
if __name__=='__main__':
 sel=[i for i in co if co[i]['part']=='check'];a=[]
 with cf.ThreadPoolExecutor(2)as pool:
  for l in pool.map(step,sel):
   a+=l;print(len(a)//10,l[0]['i'],flush=True)
 export('arithmetic',a);aggregate(a)
