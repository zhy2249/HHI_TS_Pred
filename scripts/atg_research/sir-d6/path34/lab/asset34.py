from check34 import *
from panel34 import bins,apps,previous
from out34 import send34
def resource34(save=False):
 layout=[];summary=[]
 for k,f in bins.items():
  s=subprocess.check_output(['size','-A',f],text=True)
  a={q.split()[0]:int(q.split()[1])for q in s.splitlines()if q.startswith('.')}
  layout.append(dict(label=k,size=f.stat().st_size,code=a['.text'],rodata=a['.rodata'],bss=a['.bss'],tls=a.get('.tbss',0),sha=sha(f)))
  if k not in names:continue
  data=subprocess.check_output(['nm','-CS',f.parent/'RouteBin.o'],text=True)
  def count(w):return sum(int(z.split()[1],16)for z in data.splitlines()if z.endswith(w))
  assert count('stage2::model')==12432 and count('stage2::state')==640 and count('mapped24::odds')==196 and a['.tbss']==640
  assert 13918+196+20+1362+160*48+592+592+296+64+455*4==26540
  summary.append(dict(label=k,base=13918,odds=196,route=20,slot=1362,record=7680,learn=592,direction=592,feedback=296,remap=64,observation=1820,fixed=26540,packed=12406,object=12432,extra=640,state=1744,temporary=48))
 send34('memory',summary,save);send34('sections',layout,save)
 d=[]
 for k in bins:
  sub=[r for r in tab34('ctc')if r['label']==k]
  assert len(sub)==44 and len({v['identity']for v in sub})==1 and all(v['decoder']==apps[k]for v in sub)
  d.append(dict(label=k,signal=sub[0]['identity'],decoder=apps[k],freeze=sha(pub34/'frozen.json'),plan=sha(pub34/'matrix34.json'),points=44,frames=1424,status='new'if k in names else'reused',weights=next((v['packed']for v in tab34('cards')if v['label']==k),'prior')))
 send34('catalog',d,save)
if __name__=='__main__':resource34(True)
