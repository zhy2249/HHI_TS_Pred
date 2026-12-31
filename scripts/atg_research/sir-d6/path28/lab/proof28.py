from ctc28 import *
from streams import nal,typ
def prove():
 check_executables();rows=take('ctc')
 assert len(rows)==1496 and len({(u['cid'],u['label'])for u in rows})==1496
 tested=[];checks=[]
 for x in points:
  cid=x['cid'];basefile,md=original(x)
  assert hashlib.sha256('\n'.join(md).encode()).hexdigest()==match[cid]['order_sha']
  g={v['label']:v for v in rows if v['cid']==cid}
  assert set(g)==set(labels)
  for tag,u in g.items():
   lg=data_dir(x,tag)/('once_'+tag+'.log')
   assert sha(file0(x,tag))==u['stream']and count(file0(x,tag).read_bytes())==int(u['bits'])
   assert sha(lg)==u['log']and manifest[tag]==u['decoder']and int(u['checked'])==len(md)
   assert verifylog(lg,md,tag)['checked']==len(md)
  packet=read(folder(x)/'packet.csv');assert len(packet)==7
  for rec in packet:
   tag=codes[int(rec['id'])];u=g[tag]
   assert (u['order'],u['payload'],u['events'])==(rec['digest'],rec['payload'],rec['n'])
   tested.append(dict(cid=cid,case=x['case'],label=tag,**rec))
  checks.append(dict(cid=cid,case=x['case'],frames=x['frames'],source=sha(basefile),truth=match[cid]['order_sha'],**{k:g[k]['stream']for k in frozen}))
 export('packets',tested);export('checks',checks)
 print('verified',len(tested),sum(int(r['frames'])for r in checks))
def bad():
 out=[]
 for tag in frozen:
  for src in ['Current','567','A4','Wave18','Split21','Share21','Thin21','Pulse23','Trim23','Small23','Mini23',*base.base.base.base.frozen,*base.base.base.frozen,*base.base.frozen,*base.frozen,'Unknown',*frozen]:
   if src==tag:continue
   h,b=nal(file0(points[0],src if src!='Unknown'else 'Current').read_bytes())[0];assert typ(b)==17
   x=signal(h+b,0xd6ff)if src=='Unknown'else h+b
   f=wk/'ctc'/('neg_'+src+'.sps')
   f.write_bytes(x)
   r=subprocess.run([decoders[tag],'-b',f],cwd=root,text=True,capture_output=True)
   err='expected D6-28 signal'if src=='Current'else 'expected unique SIR-D6-28 identity'
   assert r.returncode and'POC 'not in r.stdout and err in r.stdout+r.stderr,(tag,src,r.returncode,r.stdout[-160:])
   out.append(dict(app=tag,source=src,frames=0,code=r.returncode,reason=err))
 export('negative',out)
 print('mismatched',len(out))
if __name__=='__main__':prove();bad()
