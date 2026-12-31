from build35 import *
from compact35 import dual,code35
from charge21 import source
import concurrent.futures as cf
from ctc30 import run_log
import check35
def choose():
 a=[r for r in tab35('flat_roll')if r['cfg']=='all'and r['label']in dual]
 assert len(a)==4
 return min(a,key=lambda r:float(r['vsLine']))['label']
def reader(k):
 return exe(choose())if k=='Line35'else exe(k)
def recover():
 out=[]
 for n,k,c in plans:
  f=reader(n)
  text=subprocess.check_output(['nm','-CS',f.parent/'RouteBin.o'],text=True)
  def symbol(s):return sum(int(z.split()[1],16)for z in text.splitlines()if z.endswith(s))
  item=next(v for v in tab35('cards')if v['label']==n)
  data=subprocess.check_output(['size','-A',f],text=True)
  z={q.split()[0]:int(q.split()[1])for q in data.splitlines() if q.startswith('.')}
  assert symbol('mapped24::odds')==196 and symbol('stage2::state')==640==z['.tbss']
  out.append(dict(**item,app=sha(f),layout=f.parent.name,model=symbol('stage2::model'),live=symbol('stage2::state'),total=1104+symbol('stage2::state'),text=z['.text'],rodata=z['.rodata'],bss=z['.bss']))
 return out
def approve(save=True):
 chosen=choose();a,b=code35(chosen)
 assert (work35/chosen/'Basis35.h').read_text()==a and (work35/chosen/'RouteBin.cpp').read_text()==b
 results=recover();v=tab35('native_select');rec=[]
 for r in v:
  if r['label']=='Line35':
   i=r['i'];a=co[i];ref=source[a['source']];f=reader('Line35');folder=check35.folder(i)
   g=folder/'deployed.log';p=folder/'Line35.bin'
   assert sha(p)==r['stream']
   if save:run_log([f,'-b',p,'--SEIDecodedPictureHash=1'],root,g)
   t=g.read_text(errors='replace')
   assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',t)==ref['md5']and 'mode=Line35' in t
   r=dict(r,program=sha(f),log=sha(g))
  rec.append(r)
 for k,u in [('deployed',rec),('versions',results)]:
  if save:save35(k,u)
  assert tab35(k)==[{a:str(b)for a,b in z.items()}for z in u]
 if save:print('matched',chosen,len(rec))
if __name__=='__main__':approve()
