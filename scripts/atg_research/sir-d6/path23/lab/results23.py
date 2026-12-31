from twentythree import *
import math
def collect(save=True):
 d={}
 ref={z['label']:z for z in tab21('memory')}
 mem=[];tags=tab23('cards')
 for k in ('567','Sum512','Pair17','Wave18','Split21','Thin21','Share21'):
  u=ref[k].copy()
  if k=='Split21':u['label']='Fuse22';u['object_extra']='47392'
  mem.append(u)
 for a in tags:
  u=ref['Split21'].copy();width=int(a['width'])
  v,=[x for x in tab23('state')if int(x['width'])==width]
  u.update(label=a['name'],weights=27344+108+3*width*47,base=a['carrier'],fixed=a['fixed'],object_extra=v['object'],other_history=10044-6016+int(v['live']))
  assert int(u['fixed'])==sum(int(u[k])for k in ('base','weights','cal','border','selector','signs'))
  mem.append(u)
 d['memory']=mem
 checks=tab23('review');references={u['name']for u in tags}
 assert len(checks)==245
 stab=[]
 for k,rows in by([a for a in tab23('bd')if a['label']in references],lambda v:(v['label'],v['ref'],v['cfg'])).items():
  v=[float(r['bd_611_pct'])for r in rows]
  shift=[mean(v[:j]+v[j+1:])for j in range(len(v))]
  stab.append(dict(label=k[0],ref=k[1],cfg=k[2],clips=len(v),saves=sum(x<0 for x in v),avg=mean(v),best=min(v),worst=max(v),low=min(shift),high=max(shift)))
 d['stability']=stab
 trials=[]
 def add(meta,table,pick,desc):
  for v in [x for x in tab23(table+'_select_summary')if int(x['id'])==pick]:
   trials.append(dict(stage=meta,tag=desc,key=table,index=pick,**{k:v[k]for k in ('cfg','n','clips','cost','first','later','payload','turn')}))
 for i,desc in [(0,'control-8'),(3,'mixed-8'),(5,'control-16'),(10,'latent-16'),(14,'mixed-16'),(15,'mixed-16-offset')]:add('basis','basis_r4_0',i,desc)
 for i,desc in [(2,'dual-16-pass3'),(7,'dual-16-offset'),(15,'dual-8-pass6')]:add('loop','sweep_r4_0',i,desc)
 add('loop','sweep_r4_1',11,'one-pole-16')
 for i in (1,2,4,8):add('batch',f'sweep_r{i}_0',7,'offset-16-write'+str(i))
 for i,desc in [(0,'init'),(6,'fitted'),(7,'no-gain-floor'),(8,'floor4'),(9,'no-origin'),(10,'no-offset'),(21,'no-product'),(30,'eight')]:
  add('tied','root_r1_0',i,desc)
 add('tied','root_r1_2',6,'wrong-error')
 add('tied','root_r4_0',6,'hold-4')
 for i,desc in [(36,'open-init'),(39,'open-3'),(42,'open-7'),(43,'open-no-floor'),(44,'open-no-offset')]:
  add('variable','root_r1_1',i,desc)
 d['effects']=trials
 x=tab23('ctc')
 catalog=[];freeze=sha(pub23/'frozen.json')
 prior={a['label']:a for a in tab21('catalog')}
 for name,rows in by(x,lambda v:v['label']).items():
  assert len(rows)==44 and len({r['cid']for r in rows})==44
  assert len({r['decoder']for r in rows})==len({r['identity']for r in rows})==1
  hash0=rows[0]['decoder'];state='reused';v=prior.get(name)
  if v:
   assert hash0==v['reader']
   weights,arch=v['weights'],v['conditions']
  else:
   state='checked';q,=[a for a in tags if a['name']==name]
   weights,arch=q['sha'],q['syntax']
  catalog.append(dict(label=name,signal=rows[0]['identity'],program=hash0,plan=freeze,status=state,points=44,frames=sum(int(r['checked'])for r in rows),weights=weights,syntax=arch))
 d['catalog']=catalog
 for key,data in d.items():
  if save:save23(key,data)
  else:assert tab23(key)==[{k:str(v)for k,v in r.items()}for r in data],key
def elf():
 from ctc23 import decoders,frozen
 z=[]
 for name in ['Current','567','Split21','Fuse22',*frozen]:
  f=decoders[name];raw=subprocess.check_output(['size','-A',f],text=True)
  a={r.split()[0]:int(r.split()[1])for r in raw.splitlines() if r.startswith('.')}
  z.append(dict(label=name,bytes=f.stat().st_size,text=a['.text'],rodata=a['.rodata'],bss=a['.bss'],app=sha(f)))
 save23('binaries',z)
if __name__=='__main__':collect();elf()
