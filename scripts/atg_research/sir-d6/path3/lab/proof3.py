from doctc import *
from streams import nal,typ
def proof():
 check_executables()
 rows=take('ctc');assert len(rows)==len(set((x['cid'],x['label'])for x in rows))==264
 checks=[];usage=[]
 for x in points:
  w=folder(x);a=origin(x);cid=x['cid']
  src,md=original(x)
  z=match[cid]
  assert hashlib.sha256('\n'.join(md).encode()).hexdigest()==z['order_sha']
  assert z['capture']==sha(a/'fields.bin')and z['capture_log']==sha(a/'collect.log')
  res={b['label']:b for b in rows if b['cid']==cid}
  assert set(res)==set(labels)
  for tag,b in res.items():
   lg=(w if tag in frozen else a)/('once_'+tag+'.log')
   assert sha(lg)==b['log'] and b['decoder']==manifest[tag] and b['stream']==sha(file0(x,tag))
   assert int(b['checked'])==len(md)==verifylog(lg,md,tag)['checked']
   assert b['bits']==str(count(file0(x,tag).read_bytes()))
  packets=read(w/'packet.csv')
  assert len(packets)==5
  for pkt in packets:
   tag=codes[int(pkt['id'])];b=res[tag]
   assert b['order']==pkt['digest'] and b['events']==pkt['n'] and b['payload']==pkt['payload']
   assert b['frames']==pkt['frames'] and pkt['ep']==x['ep']
   usage.append(dict(cid=cid,cfg=x['cfg'],seq=x['seq'],qp=x['qp'],label=tag,events=pkt['n'],ep=pkt['ep'],converted=pkt['converted'],pct=float(pkt['converted'])/float(pkt['ep'])*100))
  checks.append(dict(**z,flux8_exact=1,added_readers=2,R38=res['R38']['stream'],R10=res['R10']['stream']))
 export('match',checks);export('ep',usage)
 for tag in ('Flux8','R38','R10'):
  q=[a for a in usage if a['label']==tag];ep=sum(int(z['ep'])for z in q)
  print(tag,ep,sum(int(z['converted'])for z in q)/ep)
 print('proof',len(checks),len(rows),sum(int(x['frames'])for x in points),sum(int(x['events'])for x in checks))
def scalar():
 b=take('scalar');m=take('lift_select_points')+take('final_check_points')
 for z in b:
  tag,scope=('Profile8','3')if z['label']=='R38'else('Profile4','2')
  q,=[x for x in m if x['key']==tag and x['scope']==scope and x['i']==z['i']]
  assert q['n']==z['events']and q['digest']==z['digest']and q['sat']=='0'
 assert len(b)==len(set((x['i'],x['label'])for x in b))==120
 for k,q in by(b,lambda a:a['label']).items():
  print(k,*[sum(int(x[a])for x in q)for a in ('events','frames','active','publishes')])
 u=take('quant0')
 assert len(u)==60
 print('J0',sum(int(x['events'])for x in u),sum(int(x['rows_differ'])for x in u),sum(float(x['total_bits_J0_minus_Flux8'])for x in u))
def headers():
 reject=[]
 for name,reader,pattern in [('Current','R38','expected D6-03B signal'),('567','R10','expected unique SIR-D6-03B identity'),('Flux8','R38','expected unique SIR-D6-03B identity'),('A4','R38','expected unique SIR-D6-03B identity'),('Unknown','R10','expected unique SIR-D6-03B identity'),('R38','567','model mismatch'),('R10','Flux8','expected unique SIR-D6-02 identity')]:
  u=file0(points[0],name if name!='Unknown' else 'Current').read_bytes()
  a,b0=nal(u)[0];assert typ(b0)==17
  h=a+b0 if name!='Unknown'else signal(a+b0,0xd6ff)
  path=wk/'ctc'/('negative_'+name+'.sps');path.write_bytes(h)
  v=subprocess.run([decoders[reader],'-b',path],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  assert v.returncode!=0 and 'POC 'not in v.stdout and pattern in v.stdout,(name,v.stdout[-240:])
  reject.append(dict(source=name,app=reader,bytes=len(h),exit=v.returncode,frames=0,matched=pattern))
 export('negative',reject)
 print('rejected',len(reject))

def timers():
 z=take('times');assert len(z)==len(set((r['cid'],r['cycle'],r['label'])for r in z))==180
 for p0 in points:
  if not selected(p0):continue
  _,md=original(p0);fold=folder(p0);rec=[x for x in z if x['cid']==p0['cid']]
  assert len(rec)==30
  for x in rec:
   tag=x['label'];f=fold/(x['job']+'_'+tag+'.log')
   assert verifylog(f,md,tag)['checked']==int(x['checked'])==int(p0['frames'])and sha(f)==x['log'] and manifest[tag]==x['app']
   assert x['stream']==sha(file0(p0,tag))and int(x['core'])==(2 if p0['cfg']=='LB'else 6)
 print('time',len(z),sum(int(x['checked'])for x in z))
if __name__=='__main__':
 scalar();proof();headers()
 if 'timers'in sys.argv:timers()
