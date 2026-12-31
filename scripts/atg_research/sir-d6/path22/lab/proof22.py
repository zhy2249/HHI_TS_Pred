from twentytwo import *
from audit22 import study
import ctc21 as parent
from streams import nal,typ
def reject():
 data=[]
 for r in ['Fuse22','Reuse22']:
  for q in ('Current','567','Sum21','Share21','Thin21','Wave18','Unknown'):
   f=parent.file0(parent.points[0],q if q!='Unknown'else 'Current')
   a,b=nal(f.read_bytes())[0];assert typ(b)==17
   raw=a+b if q!='Unknown'else parent.signal(a+b,0xd6ff)
   path=work22/'audit'/('negative_'+q+'.sps');path.write_bytes(raw)
   run=subprocess.run([work22/r,'-b',path],cwd=root,capture_output=True,text=True)
   msg=run.stdout+run.stderr
   error='expected D6-21 signal'if q=='Current'else 'expected unique SIR-D6-21 identity'
   assert run.returncode and 'POC 'not in msg and error in msg,(q,msg[-200:])
   data.append(dict(source=q,app=r,bytes=len(raw),exit=run.returncode,frames=0,reason=error))
 save22('negative',data)
def receipts():
 import timer22,window22,native22
 for k,label in [(timer22,'profile'),(window22,'layer'),(native22,'causal')]:
  for r in tab22(label):
   log=work22/label/r['i']/(r['cycle']+'_'+r['label']+'.log')
   assert sha(log)==r['log']
   items=k.inputs(r['i']);n=int(r['n'])
   assert n==items[-1] and sha(items[-3])==r['stream']
   assert k.valid(log,items[-2],r['label'],n)==int(r['diff'])
   assert sha(k.active(r['label']))==r['app']
 print('all BVI receipts verified')
def catalog():
 seals=[]
 for k in ['Current','567','Split21','Reuse22','Fuse22']:
  f=parent.decoders[k]if k in ('Current','567','Split21')else work22/k
  m='Split21'if k.endswith('22')else k
  s,=[v for v in tab21('catalog')if v['label']==m]
  seals.append(dict(label=k,identity=parent.identities.get(m,'Current'),executable=sha(f),frozen=sha(pub22/'frozen.json'),stream=m,fixed=0 if k=='Current'else (22235 if k=='567'else 47457)))
 save22('catalog',seals)
if __name__=='__main__':
 study(True);reject();catalog();receipts()
