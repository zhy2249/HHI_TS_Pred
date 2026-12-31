from thirtyfour import *
def rank34(save=True):
 rows=tab34('orbit');direct=[];summ=[]
 ref={u['i']:u for u in tab30('integer')if u['label']=='Slim30'}
 for i,v in by(rows,lambda a:a['i']).items():
  q=co[i];assert len(v)==19 and q['part']=='select'
  for a in v:
   assert q['regular']==a['n']
   x=v[0];assert x['label']=='Slim30' and all(ref[i][k]==x[k]for k in ('digest','payload'))
   def d(r,k):return 100*(float(r[k])-float(a[k]))/int(q['bits'])
   r0=next(u for u in v if u['label']=='R0p'+a['label'][-1])
   direct.append(dict(label=a['label'],i=i,cfg=q['cfg'],qp=q['qp'],seq=q['seq'],vsControl=d(r0,'payload'),**{k:d(x,k)for k in ('payload','cost','first','sig','gt','remaining')}))
 for (label,cfg),v in by(direct,lambda x:(x['label'],x['cfg'])).items():
  grp=by(v,lambda x:x['seq']);assert len(grp)==4
  z=lambda k:[mean(u[k]for u in vv)for vv in grp.values()]
  summ.append(dict(label=label,cfg=cfg,n=len(v),**{k:mean(z(k))for k in ('payload','cost','first','sig','gt','remaining','vsControl')},wins=sum(u['payload']>0 for u in v),lo=min(z('payload')),hi=max(z('payload'))))
 for k,y in [('orbit_points',direct),('orbit_total',summ)]:
  if save:save34(k,y)
  assert tab34(k)==[{key:str(t)for key,t in r.items()}for r in y]
 if save:
  for l,z0 in by(summ,lambda x:x['label']).items():
   print(l,*['%.5f (%d/%d) %.4f'%(r['payload'],r['wins'],r['n'],r['vsControl'])for r in z0])
if __name__=='__main__':rank34()
