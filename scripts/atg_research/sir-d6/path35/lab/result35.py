from thirtyfive import *
def report35(save=False):
 a=tab35('score');ref={r['i']:r for r in tab34('orbit')if r['label']=='R2p0'}
 arms={x['label']:x for x in tab35('options')};assert len(a)==925
 each=[];roll=[]
 for i,z in by(a,lambda r:r['i']).items():
  assert len(z)==37
  q=co[i];base=z[0];assert base['label']=='Radius34' and base['digest']==ref[i]['digest']and base['bits']==ref[i]['payload']
  metrics={u['label']:u for u in z}
  for r in z[1:]:
   label=r['label'];card=arms[label];ctrl=metrics['P0e'+card['phase']]
   inc=lambda k:100*(float(base[k])-float(r[k]))/int(q['bits'])
   each.append(dict(label=label,cfg=q['cfg'],seq=q['seq'],qp=q['qp'],i=i,**{k:inc(k)for k in ('bits','cost','first','other','sig','gt1','tail')},vsCtrl=100*(int(ctrl['bits'])-int(r['bits']))/int(q['bits']),held=100*int(r['held'])/int(q['regular'])))
 for (n,c),x in by(each,lambda a:(a['label'],a['cfg'])).items():
  clips=by(x,lambda u:u['seq'])
  score=lambda k:[mean(r[k]for r in z)for z in clips.values()]
  v=arms[n]
  roll.append(dict(label=n,cfg=c,n=len(x),**{k:v[k]for k in ['score','tied','end','N','phase']},**{k:mean(score(k))for k in ('bits','cost','vsCtrl','other','sig','gt1','tail','first','held')},wins=sum(float(u['bits'])>0 for u in x),low=min(score('bits')),high=max(score('bits'))))
 for k,z in [('cost',each),('roll',roll)]:
  if save:save35(k,z)
  assert tab35(k)==[{t:str(v)for t,v in r.items()}for r in z]
 if save:
  for key in range(18):
   groups=[next(q for q in roll if q['label']==f'P{key}e{j}'and q['cfg']==c)for j in (0,1)for c in ('LB','RA')]
   print(key,*(round(z['bits'],5)for z in groups),round(groups[0]['held'],3))
if __name__=='__main__':report35(True)
