from ctc21 import *
from streams import nal,typ
def proof():
 check_executables()
 rows=take('ctc');assert len(rows)==len(set((x['cid'],x['label'])for x in rows))==440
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
   lg=data_dir(x,tag)/('once_'+tag+'.log')
   assert sha(lg)==b['log'] and b['decoder']==manifest[tag] and b['stream']==sha(file0(x,tag))
   assert int(b['checked'])==len(md)==verifylog(lg,md,tag)['checked']
   assert b['bits']==str(count(file0(x,tag).read_bytes()))
  cap=prior/'work/ctc'/cid.zfill(3)/'node';d=json.loads((cap/'verified.json').read_text())
  assert d['app']==manifest['node_reader'] and sha(cap/'node.data')==d['node']and sha(cap/'read.log')==d['log']
  assert d['src']==x['source']and d['events']==z['events']
  assert md==re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(cap/'read.log').read_text())
  packets=read(w/'packet.csv')
  assert len(packets)==7
  for pkt in packets:
   tag=codes[int(pkt['id'])];b=res[tag]
   assert b['order']==pkt['digest'] and b['events']==pkt['n'] and b['payload']==pkt['payload']
   assert b['frames']==pkt['frames'] and pkt['ep']==x['ep']
   usage.append(dict(cid=cid,cfg=x['cfg'],seq=x['seq'],qp=x['qp'],label=tag,events=pkt['n'],ep=pkt['ep'],converted=pkt['converted'],pct=float(pkt['converted'])/float(pkt['ep'])*100))
  checks.append(dict(**z,nodes=d["nodes"],node=d["node"],nodeLog=d["log"],wave18_exact=1,added_readers=4,Share21=res["Share21"]["stream"],Thin21=res["Thin21"]["stream"],Sum21=res['Sum21']['stream'],Split21=res['Split21']['stream']))
 export('match',checks);export('ep',usage)
 for tag in ('Wave18',*frozen):
  q=[a for a in usage if a['label']==tag];ep=sum(int(z['ep'])for z in q)
  print(tag,ep,sum(int(z['converted'])for z in q)/ep)
 print('proof',len(checks),len(rows),sum(int(x['frames'])for x in points),sum(int(x['events'])for x in checks))
def headers():
 reject=[]
 for name,reader,pattern in [('Current','Sum21','expected D6-21 signal')]+[(k,'Split21','expected unique SIR-D6-21 identity')for k in ['567','A4','Wave18','Swift18','Byte18','Pair17','Lean17','One17','Sum384','Sum512','Arc512','Arc384','PrismS','PrismH','Axis8','Axis4','Pulse8','Pulse4','Scale8','Scale4','Flow8','Flow4','Proj4','Edge4','C8','Fold16','P128','Unknown']]+[(x,y,'expected unique SIR-D6-21 identity')for x in frozen for y in frozen if x!=y]+[('Thin21','567','model mismatch'),('Share21','Wave18','expected unique SIR-D6-18 identity')]:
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
 z=take('times');assert len(z)==len(set((r['cid'],r['cycle'],r['label'])for r in z))==336
 for p0 in points:
  if not selected(p0):continue
  _,md=original(p0);fold=folder(p0);rec=[x for x in z if x['cid']==p0['cid']]
  assert len(rec)==56
  for x in rec:
   tag=x['label'];f=fold/(x['job']+'_'+tag+'.log')
   assert verifylog(f,md,tag)['checked']==int(x['checked'])==int(p0['frames'])and sha(f)==x['log'] and manifest[tag]==x['app']
   assert x['stream']==sha(file0(p0,tag))and int(x['core'])==(2 if p0['cfg']=='LB'else 6)
 print('time',len(z),sum(int(x['checked'])for x in z))
if __name__=='__main__':
 proof();headers()
 if 'timers'in sys.argv:timers()
