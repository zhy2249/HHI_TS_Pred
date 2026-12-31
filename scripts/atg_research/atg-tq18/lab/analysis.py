"""Analyze already validated native TQ18 CSVs. Adjusted curves are sensitivity checks only."""
from results import *
from collections import defaultdict
def num(x):
 try:return int(x)
 except ValueError:
  try:return float(x)
  except ValueError:return x
def readtab(x):
 return [{k:num(z)for k,z in r.items()}for r in read(tab/(x+'.csv'))]
def apply(rr,mode):
 r=[v.copy() for v in rr]
 for k in r:
  if mode=='restore_2':
   k['test_rate_kbps']*=1+2*k['hidden']/k['test_bits']
  if mode=='without_sps_extension':
   k['test_rate_kbps']*=1-24*k['sps']/k['test_bits']
  if mode=='replace_chroma':
   for uv in 'uv':k['test_psnr_'+uv+'_db']=k['anchor_psnr_'+uv+'_db']
 a=led.sequence_result(r)
 if a['status']!='complete':return dict(status=a['status'],**{k:'' for k in led.BD})
 return dict(status='sensitivity',**{k:a[k]for k in led.BD})
def analyze(strict=False):
 led.self_test()
 pts=readtab('points');xs=readtab('pairs');cs=readtab('curves')
 ix={(p['cfg'],p['seq'],p['mode'],p['qp']):p for p in pts}
 frame_ix=defaultdict(dict)
 for f in readtab('frames'):
  key=f['cfg'],f['seq'],f['mode'],f['qp0'];frame_ix[key][f['poc']]=f
 compared=[]; phases=[];terms=[];groups=[]
 for row in cs:
  c,t,m,b=[row[f] for f in ['cfg','seq','mode','ref']]
  base=dict(cfg=c,seq=t,mode=m,ref=b)
  rr=sorted((x for x in xs if (x['cfg'],x['seq'],x['method'],x['ref'])==(c,t,m,b)),key=lambda x:x['qp'])
  assert [x['qp'] for x in rr]==Q
  for x in rr:
   q=x['qp'];p=ix[c,t,m,q];a=ix[c,t,b,q]
   x['sps']=p['headerCount']
   target=frame_ix[c,t,m,q];source=frame_ix[c,t,b,q]
   assert set(target)==set(source)
   assert all(target[j]['frame']==source[j]['frame']and target[j]['qp']==source[j]['qp'] for j in target)
   compared.append(dict(**base,qp=q,raw_diff_bits=p['bits']-a['bits'],raw_diff_pct=x['bit_diff'],dy=p['y']-a['y'],du=p['u']-a['u'],dv=p['v']-a['v'],
     same_recon=sum(target[j]['md5']==source[j]['md5']for j in target),frames=p['n'],hidden=p['hidden'],newBasis=p['newBasis'],ref_hidden=a['hidden'],
     side_delta_pct=200*(p['hidden']-a['hidden'])/a['bits'],headers=p['headerCount'],ref_headers=a['headerCount'],I_share_anchor=100*a['Ibits']/a['bits']))
  for part in ['I','other']:
   def keep(f):return (f['frame']=='I')==(part=='I')
   def aggr(mode,q):
    x=[f for f in frame_ix[c,t,mode,q].values()if keep(f)]
    return dict(kbps=sum(f['bits']for f in x),**{k:stat.mean(f[k] for f in x)for k in 'yuv'})if x else {}
   if not aggr(m,22):continue
   rr2=[dict(qp=q,anchor_record_status='pass',test_record_status='pass',status='measured',**{'anchor_'+k:x for k,x in measure(aggr(b,q)).items()},**{'test_'+k:x for k,x in measure(aggr(m,q)).items()}) for q in Q]
   r=led.sequence_result(rr2)
   phases.append(dict(**base,subset=part,frames=sum(keep(f)for f in frame_ix[c,t,m,22].values()),**{k:r[k]for k in [*led.BD,'status']}))
  if b!='Current':continue
  for variant in ['as_run','restore_2','without_sps_extension','replace_chroma']:
   z=apply(rr,variant)
   if variant=='as_run':assert abs(z['bd_611_pct']-row['bd_611_pct'])<1e-8
   terms.append(dict(**base,what=variant,**z))
  for i,x in enumerate(rr):
   p=rr[:i]+rr[i+1:]
   mix=rr.copy();s=rr[i].copy()
   for col in ['rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db']:s['test_'+col]=s['anchor_'+col]
   mix[i]=s
   groups.append(dict(**base,replaced=x['qp'],**apply(mix,'replace_one')))
 if strict:assert len(compared)==72 and len(phases)==30 and len(groups)==48
 for k,x in [('change',compared),('frame_type',phases),('sensitivity',terms),('leave',groups)]:
  if x:write(tab/(k+'.csv'),x)
 for z in terms:print(z['cfg'],z['seq'],z['mode'],z['what'],round(z['bd_611_pct'],4)if z['bd_611_pct']!='' else 'n/a')
if __name__=='__main__':analyze('strict'in sys.argv)
