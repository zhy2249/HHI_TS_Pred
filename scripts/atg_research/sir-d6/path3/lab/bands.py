from proj import *
import math
def go():
 data=[]
 for part in ['train','select']:
  rows=take('bands_'+part)
  z=by(rows,lambda x:(x['role'],x['scope'],x['memory'],x['source']))
  assert len(z)==38*36
  for (role,axis,sz,h),vals in z.items():
   for cfg in ['LB','RA']:
    q=by([v for v in vals if co[v['i']]['cfg']==cfg],lambda r:co[r['i']]['seq'])
    G,H,V=(mean(mean(float(v[key])*100/int(co[v['i']]['bits'])for v in a)for a in q.values())for key in ['g','h','v'])
    data.append(dict(part=part,cfg=cfg,role=role,scope=axis,sz=sz,feature=h,G=G,H=H,V=V))
 export('response',data)
 score=[]
 for (cfg,a,l,h),z in by(data,lambda x:(x['cfg'],x['scope'],x['sz'],x['feature'])).items():
  train={r['role']:r for r in z if r['part']=='train'};sel={r['role']:r for r in z if r['part']=='select'}
  def term(u):
   # Local second order projection, not a realized coding gain
   return max(-1.,min(1.,u['G']/(u['H']+.0001)))
  def gain(s,u):return (s*u['G']-.5*s*s*u['H'])/math.log(2.)
  def up(x):
   b=min(1.,abs(x['G'])/(2*(1-math.log(2.))*x['V']+1e-13));return (abs(x['G'])*b-(1-math.log(2.))*x['V']*b*b)/math.log(2.)
  def comb(q):return {k:sum(x[k]for x in q.values())for k in ('G','H','V')}
  x=comb(train);y=comb(sel)
  score.append(dict(cfg=cfg,scope=a,memory=l,feature=h,coef=term(x),quadratic=gain(term(x),y),per_role=sum(gain(term(train[k]),v)for k,v in sel.items()),upper=up(y),upper_roles=sum(up(v)for v in sel.values())))
 export('effects',score)
 for a in sorted(by(score,lambda v:(v['scope'],v['feature'],v['memory'])).values(),key=lambda z:-mean(t['per_role']for t in z))[:11]:
  print(a[0]['scope'],a[0]['feature'],a[0]['memory'],*[','.join(f"{v[k]:.5f}"for k in ('coef','quadratic','per_role','upper_roles'))for v in a])
if __name__=='__main__':go()
