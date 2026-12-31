from native33 import *
from streams import nal,typ
from ctc30 import signal
import rd30
def rd33(save=True):
 records=tab30('ctc');assert len(records)==1760
 pairs=[(k,'Current')for k in parents[1:]]+[(k,'567')for k in names]
 src=[u for u in records if u['label']in parents]
 assert len(src)==220
 for r in src:assert int(r['checked'])==int(r['frames'])
 save_ids,save_pairs=rd30.ids,rd30.pairs
 try:
  rd30.ids=parents;rd30.pairs=pairs
  result=rd30.table(src,True)
 finally:rd30.ids=save_ids;rd30.pairs=save_pairs
 def commit(tag,rows):
  if save:save33(tag,rows)
  assert tab33(tag)==[{k:str(v)for k,v in r.items()}for r in rows]
 for tag,rows in zip(('bd','bd_summary','qp','qp_summary'),result):
  old=[u for u in tab30(tag) if (u['label'],u['ref'])in pairs]
  assert len(old)==len(rows)
  def key(r):return tuple(str(r.get(k,'')) for k in ('label','ref','cfg','seq','qp','scope'))
  prior={key(v):v for v in old}
  for x in rows:assert all(abs(float(prior[key(x)][k])-x[k])<1e-12 for k in rd30.components)
  commit(tag,rows)
 commit('source',src)
 for line in result[1]:
  if line['scope']in ('LB7','RAC'):print(line['label'],line['ref'],line['scope'],line['bd_611_pct'])
def bad():
 out=[]
 for label in names:
  for tag in [*parents,'Unknown']:
   if tag==label:continue
   h,b=nal(file0(points[0],tag if tag!='Unknown'else 'Current').read_bytes())[0];assert typ(b)==17
   data=signal(h+b,0xd6ff)if tag=='Unknown'else h+b
   f=work33/('wrong_'+tag+'.sps');f.write_bytes(data)
   r=subprocess.run([bins['Small'+label],'-b',f],cwd=root,text=True,capture_output=True)
   err='expected D6-30 signal'if tag=='Current'else 'expected unique SIR-D6-30 identity'
   assert r.returncode and 'POC 'not in r.stdout and err in r.stdout+r.stderr
   out.append(dict(label=label,source=tag,frames=0,code=r.returncode,reason=err))
 assert len(out)==15;save33('negative',out)
if __name__=='__main__':rd33();bad()
