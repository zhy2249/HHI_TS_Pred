from runctc import *
def proof():
 check_executables();rows=take('ctc');assert len(rows)==len({x['cid']+'_'+x['label']for x in rows})==220
 qlist=[];seen=set()
 for p0 in points:
  id0=p0['cid'];name=p0['case'];fold=folder(p0)
  src,md=original(p0);a=json.loads((fold/'capture.json').read_text())
  assert a['source']==p0['source']and a['digest']==sha(fold/'fields.bin')and a['log']==sha(fold/'collect.log')
  assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(fold/'collect.log').read_text())==md
  assert a['audit'][5:]==[len(md),0,0]
  pop=[r for r in rows if r['cid']==id0];assert len(pop)==5
  for r in pop:
   tag=r['label'];g=fold/('once_'+tag+'.log')
   assert r['log']==sha(g) and verifylog(g,md,tag)['checked']==int(r['checked'])==int(p0['frames'])
   assert sha(file0(p0,tag))==r['stream'] and count(file0(p0,tag).read_bytes())==int(r['bits'])
   assert r['decoder']==manifest[tag] and r['identity']==identities[tag]
   if tag in ['Current','567']:assert r['stream']==ref[name,'0' if tag=='Current'else '567']['digest']
   if tag=='Current':assert file0(p0,tag).read_bytes()==src.read_bytes()
   seen.add((tag,id0))
  qlist.append(dict(cid=id0,case=name,frames=len(md),order_sha=hashlib.sha256('\n'.join(md).encode()).hexdigest(),capture=a['digest'],capture_log=a['log'],events=qual[name]['total'],current_exact=1,exact567=1,readers=5))
 assert len(seen)==220
 export('match',qlist)
 print('proof',len(qlist),len(seen),sum(int(r['frames'])for r in qlist),sum(int(r['events'])for r in qlist))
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
 proof()
 if 'timers'in sys.argv:timers()
