from nineteen import *
from evaluate19 import eval19
from timing19 import calc
from bridge19 import review
def diagnostic(write=True):
 for k in ('impact','preserve'):eval19(k,False)
 calc('timing',False);review('Shared19',False)
 groups=tab19('select_scores')
 tags=[]
 for cfg in ['LB','RA']:
  pool=[v for v in groups if v['kind']=='0'and v['cfg']==cfg]
  def group(i):
   t=int(i)
   if 13<=t<=16:return 'level'
   if t==31:return 'sig'
   if t==37 or t==38:return 'direct'
   if t>38:return 'ep'
   if t==33:return 'sign_pred'
   return 'other'
  for label,r in by(pool,lambda v:group(v['id'])).items():
   tags.append(dict(cfg=cfg,label=label,**{z:sum(float(v[z])for v in r)for z in ['visits','first','end','wave','host','div','match','cells']}))
  assert abs(sum(float(v['visits'])for v in pool)-100)<1e-7
 def put19(k,v):
  if write:save19(k,v)
  else:assert tab19(k)==[{a:str(b)for a,b in r.items()}for r in v]
 put19('traffic',tags)
 rows=[]
 for cfg in ['LB','RA']:
  for j,label in enumerate(('low','mid','high','sig','sign_pred')):
   i={int(q['code']):q for q in tab19('impact_average')if q['cfg']==cfg}
   p={int(q['code']):q for q in tab19('preserve_average')if q['cfg']==cfg}
   numerator=lambda k:int(k)+10*j
   def gather(d,c):return float(d[numerator(c)]['fee'])
   d=dict(cfg=cfg,cut=label,mask=j,head=float(i[numerator(1)]['act']),chain=float(i[numerator(2)]['skip']),resume=float(p[numerator(3)]['inside']),
    read=gather(i,1),drop=gather(i,2),terminal=gather(i,3),no_input=gather(i,4),early=gather(p,3),spatial=gather(p,4),escape=gather(p,6),retained=gather(p,5) if numerator(5)in p else '')
   a=[v for v in tab19('timing_summary')if v['cfg']==cfg and int(v['code'])==numerator(3)]
   d.update(overhead=d['early']-d['read'],time=float(a[0]['pct']) if a else '')
   rows.append(d)
 put19('diagnosis',rows)
 for r in tab19('policies'):
  z=bytes.fromhex(r['mask']);assert len(z)==49 and sum(x.bit_count()for x in z)==int(r['n'])
  i=int(r['policy']);assert z==(work19/'rules.dat').read_bytes()[i*49:i*49+49]
 assert len(tab19('digest_select'))==25 and len(tab19('digest_train'))==77
 assert all(co[v['i']]['part']==key for key in ('select','train')for v in tab19('digest_'+key))
 old={q['i']:q for q in tab18('precheck')if q['label']=='Wave18'}
 t=tab19('Shared19_native')
 assert len(t)==len(set((q['i'],q['label'],q['cycle'])for q in t))==112
 assert all(q['stream']==old[q['i']]['stream']and int(q['checked'])==int(old[q['i']]['frames'])and q['core']=='2'for q in t)
 assert sum(int(x['checked'])for x in t)==14*sum(int(q['frames'])for q in old.values())
 print('coverage, frame counts and identical inputs verified')
 return rows
if __name__=='__main__':diagnostic('check'not in sys.argv)
