from out34 import *
def compute(save=False):
 b=read34('bd');d={(q['label'],q['cid']):q for q in read34('ctc')};points=[];check=[];raw=[]
 for n in labels[3:]:
  for ref in (['Slim30']if n=='Refit34'else ['Slim30','Refit34']):
   for cfg in ['LB','RA']:
    z=[u for u in b if u['label']==n and u['ref']==ref and u['cfg']==cfg]
    assert len(z)==(7 if cfg=='LB'else 4)
    for x in z:
     other=[float(v['bd_611_pct'])for v in z if v!=x]
     check.append(dict(label=n,ref=ref,cfg=cfg,exclude=x['seq'],kept=len(other),bd611=mean(other)))
    for qp in [22,27,32,37]:
     v=[x for x in d.values()if x['label']==n and x['cfg']==cfg and int(x['qp'])==qp]
     assert len(v)==len(z)
     def fn(x,key):return 100*(int(x[key])/int(d[ref,x['cid']][key])-1)
     for x in v:raw.append(dict(label=n,ref=ref,cfg=cfg,qp=qp,seq=x['seq'],cid=x['cid'],bits=int(x['bits'])-int(d[ref,x['cid']]['bits']),rate=fn(x,'bits'),payload=fn(x,'payload'),whole=fn(x,'file_bits')))
     points.append(dict(label=n,ref=ref,cfg=cfg,qp=qp,n=len(v),rate=mean(fn(x,'bits')for x in v),wins=sum(fn(x,'bits')<0 for x in v),ties=sum(fn(x,'bits')==0 for x in v)))
 for k,v in [('omit',check),('matched',raw),('matched_qp',points)]:send34(k,v,save)
if __name__=='__main__':compute(True)
