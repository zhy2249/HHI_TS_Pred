from thirtytwo import *
from check32 import codes,exe,folder,source,signal
from streams import nal,typ
import re
def verify(part):
 test=tab32('native_'+part);expect=tab32('project_'+part)
 cases={(v['i'],v['name']):v for v in expect}
 for r in test:
  f=folder(r['i']);name=r['label'];assert sha(f/(name+'.bin'))==r['stream']
  if name in ('Current','Slim30'):continue
  txt=f/(name+'.log')
  assert sha(txt)==r['log']and sha(exe(name))==r['program']
  want=source[co[r['i']]['source']]['md5']
  assert want==re.findall(r'\[MD5:([\w,]+),\(OK\)\]',txt.read_text())and len(want)==int(r['frames'])
  v=cases[r['i'],dict(Warm32='S22',Few32='SF',Rare32='SU')[name]]
  assert v['digest']==r['digest'] and v['payload']==r['payload']
 print(part,'checked',sum(int(r['checked']) for r in test))
def bad():
 items=[];f=folder('30')
 for n in ['Warm32','Few32','Rare32']:
  for src in [*codes.values(),'Unknown']:
   if src==n:continue
   h,b=nal((f/((src if src!='Unknown'else'Current')+'.bin')).read_bytes())[0];assert typ(b)==17
   dest=work32/('wrong_'+src+'.sps');dest.write_bytes(signal(h+b,0xd7ee)if src=='Unknown'else h+b)
   r=subprocess.run([exe(n),'-b',dest],cwd=root,text=True,capture_output=True)
   reason='expected D6-32 signal'if src=='Current'else 'expected unique SIR-D6-32 identity'
   assert r.returncode and 'POC 'not in r.stdout and reason in r.stdout+r.stderr
   items.append(dict(program=n,source=src,code=r.returncode,frames=0,reason=reason))
 save32('negative',items)
def stability(save=True):
 from statistics import median
 points=tab32('pilot_time');rows=[]
 for n in ['Warm32','Few32','Rare32']:
  for c in ['LB','RA','all']:
   coef=[];d=[r for r in points if c in ('all',r['cfg'])and r['cycle']!='0']
   for k in range(7):
    samples=[]
    for i,seq in by(d,lambda r:r['i']).items():
     v=lambda name:median(float(q['cpu'])for q in seq if q['label']==name and int(q['cycle'])!=k)
     samples.append(v(n)/v('Slim30')*100)
    coef.append(mean(samples))
   rows.append(dict(label=n,cfg=c,relative=coef[0],low=min(coef[1:]),high=max(coef[1:]),delta=coef[0]-100))
 if save:save32('timing_check',rows)
 else:assert tab32('timing_check')==[{k:str(v)for k,v in r.items()}for r in rows]
 return rows
if __name__=='__main__':
 verify('select');bad()
 for v in stability():
  if v['cfg']=='all':print(v)
 if (tb32/'native_check.csv').exists():verify('check')

