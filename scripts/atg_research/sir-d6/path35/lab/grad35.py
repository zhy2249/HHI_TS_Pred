from thirtyfive import *
def report(save=False):
 out=[]
 base={(r['i'],r['label']):r for r in tab35('score')}
 for label in ['Radius34','P3e1','P16e1']:
  rows=tab35('feedback_'+label)
  assert len(rows)==425
  for (key,step,cfg),v in by(rows,lambda r:(r['plan'],r['shift'],co[r['i']]['cfg'])).items():
   def avg(fn):return mean(mean(fn(a)for a in u)for u in by(v,lambda a:co[a['i']]['seq']).values())
   def inc(current,old):return avg(lambda r:100*(float(base[r['i'],label][old])-float(r[current]))/int(co[r['i']]['bits']))
   if key=='1':assert all(r['digest']==base[r['i'],label]['digest']and r['payload']==base[r['i'],label]['bits']for r in v)
   out.append(dict(label=label,plan=key,shift=step,cfg=cfg,payload=inc('payload','bits'),fee=inc('fee','cost'),calls=avg(lambda r:100*int(r['reads'])/int(co[r['i']]['regular'])),peak=max(int(x['peak'])for x in v),**{n:avg(lambda r:100*float(r[n])/int(co[r['i']]['bits']))for n in ['sig','gt1','tail']}))
 if save:
  save35('gradient',out)
  for (k,s),v in by(out,lambda r:(r['plan'],r['shift'])).items():
   if k=='0' or s=='0':print(k,s,*[round(r['payload'],5)for r in v],round(v[0]['calls'],2))
 assert tab35('gradient')==[{k:str(v)for k,v in r.items()}for r in out]
if __name__=='__main__':report(True)
