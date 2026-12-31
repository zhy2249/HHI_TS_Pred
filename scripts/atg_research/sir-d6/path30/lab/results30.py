from thirty import *
from statistics import median
import numpy as np
def store(k,q,save=True):
 if save:save30(k,q)
 else:assert tab30(k)==[{a:str(b)for a,b in z.items()}for z in q],k
def resources(save=True):
 from ctc30 import decoders,frozen
 terms={z['name']:z for z in tab30('cards')}
 out=[];raw=[]
 for tag in ['Current','567','Joint27','Lean29',*frozen]:
  f=decoders[tag]
  v=subprocess.check_output(['size','-A',f],text=True)
  s={a.split()[0]:int(a.split()[1])for a in v.splitlines()if a.startswith('.')}
  out.append(dict(label=tag,size=f.stat().st_size,code=s['.text'],rodata=s['.rodata'],bss=s['.bss'],program=sha(f)))
  if tag in terms or tag=='Lean29':
   obj=f.parent/'RouteBin.o';r=subprocess.check_output(['nm','-CS',obj],text=True)
   size=lambda key:sum(int(t.split()[1],16)for t in r.splitlines()if t.endswith(key))
   a=size('mapped24::odds');b=size('::oddsRatio');assert a==196 and b==0
   model=size('stage2::model');live=size('stage2::state');select=size('::fallback')
   base=tag=='Lean29'
   ref=terms.get(tag,dict(params=9634,state=608,fixed=23768,route=20,banks=0,bits=0,vector=0,slope=0,gate=0))
   total=int(ref['params'])
   assert int(ref['state'])==live and model==((total+14+15)//16*16) and int(ref['route'])==select
   n=int(ref['banks']);bits=int(ref['bits'])
   if not base:
    verified=[q for q in tab30('integer')if q['label']==tag]
    assert all(int(q['bank'])==model and int(q['state'])==live for q in verified)
    assert int(ref['fixed'])==23768+int(ref['vector'])+int(ref['slope'])+int(ref['gate'])
   raw.append(dict(label=tag,params=total,selector=select,bank=model,pad=model-total,previous=14114,model=int(ref['fixed']),active=live,dynamic=1104+live,branch=48,count=n,bits=bits,book=ref['vector'],direction=ref['slope'],gate=ref['gate'],read=n*bits+(24 if n else 0),extra_mul=24 if n else 0))
 store('sections',out,save);store('layout',raw,save)
def hist(save=True):
 from ctc30 import points
 out=[]
 for x in points:
  f=d5/'work'/(x['case']+'.rich')
  assert sha(f)==x['rich']
  a=np.memmap(f,mode='r',dtype=np.dtype([('c','u2'),('pad','V7'),('role','u1'),('skip','V19'),('seq','u1'),('extra','V12')]))
  b=a[a['role']!=37];assert len(b)==int(x['regular'])
  role=b['role'];seq=b['seq']
  assert int(seq.max())+1==int(x['frames'])and np.all(seq[:-1]<=seq[1:])
  stat={}
  for d in (1,2,4,8):
   same=np.zeros(len(role),bool)
   for k in range(1,d+1):same[k:]|=(seq[k:]==seq[:-k])&(role[k:]==role[:-k])
   stat['past'+str(d)]=same.sum()*100/len(b)
  pct=100*len(b)/len(a)
  out.append(dict(cid=x['cid'],seq=x['seq'],cfg=x['cfg'],qp=x['qp'],regular=len(b),ep=len(a)-len(b),regular_pct=pct,**stat))
 store('dependency',out,save);store('dependency_summary',report(out,['regular_pct','past1','past2','past4','past8'],[]),save)
def results(save=True):
 old={r['label']:r for r in tab29('catalog')};terms={q['name']:q for q in tab30('cards')}
 catalog=[];stage=sha(pub30/'frozen.json')
 for name,q in by(tab30('ctc'),lambda r:r['label']).items():
  assert len(q)==44 and sum(int(v['frames'])for v in q)==1424
  ident,={v['identity']for v in q};key,={v['decoder']for v in q}
  if name in old:
   assert key==old[name]['program'];src=old[name]['weights'];phase='reused'
  else:
   src=terms[name]['digest'];phase='checked';assert int(ident,16)==int(terms[name]['code'],16)
  catalog.append(dict(label=name,signal=ident,program=key,plan=stage,status=phase,points=len(q),frames=1424,weights=src))
 stats=[]
 for k,g in by([v for v in tab30('bd')if v['label']in terms],lambda v:(v['label'],v['ref'],v['cfg'])).items():
  a=[float(v['bd_611_pct'])for v in g];loo=[mean(a[:j]+a[j+1:])for j in range(len(a))]
  stats.append(dict(label=k[0],ref=k[1],cfg=k[2],n=len(a),wins=sum(v<0 for v in a),mean=mean(a),best=min(a),worst=max(a),low=min(loo),high=max(loo)))
 store('catalog',catalog,save);store('stability',stats,save)
if __name__=='__main__':
 resources();hist()
 if (tb30/'bd.csv').is_file():results()
