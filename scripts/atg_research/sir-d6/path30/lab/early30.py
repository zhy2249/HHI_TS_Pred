from thirty import *
def evaluate(key='early',save=True):
 p=tab30(key)
 base={(q['i'],int(q['feedback'])):q for q in p if q['label']=='Start'}
 prev={(v['i'],int(v['name']=='V160')):v for v in tab29('merge')if v['name']in ('Lite28','V160')}
 assert set(prev)==set(base)and len(base)==50
 for v,x in base.items():assert all(prev[v][field]==x[field]for field in ('digest','payload','first')),v
 out=[]
 for x in p:
  i=x['i'];w=co[i];v=int(x['feedback']);a=base[i,v];f=100/int(w['bits'])
  d=lambda k:(float(a[k])-float(x[k]))*f
  net=d('payload');first=d('first')
  out.append(dict(i=i,cfg=w['cfg'],qp=w['qp'],seq=w['seq'],label=x['label'],feedback=v,scale=x['scale'],version=x['version'],mask=x['mask'],overflow=x['overflow'],increment=net,first=first,later=net-first,nominal=d('nominal'),cont=d('continuous_base'),vsLean=f*(float(base[i,1]['payload'])-float(x['payload']))))
 stats=report(out,'increment nominal first later cont vsLean'.split(),'label feedback scale version mask overflow'.split())
 for z in stats:
  a=[v for v in out if all(v[k]==z[k] for k in ('feedback','cfg','label','scale'))]
  z.update(wins=sum(v['increment']>0 for v in a),low=min(v['increment']for v in a),high=max(v['increment']for v in a))
 for name,r in [(key+'_points',out),(key+'_summary',stats)]:
  if save:save30(name,r)
  else:assert tab30(name)==[{k:str(v)for k,v in u.items()}for u in r]
 return stats
if __name__=='__main__':
 z=evaluate(*sys.argv[1:])
 for key,a in by(z,lambda r:(r['label'],r['scale'])).items():
  print(*key,a[0]['overflow'],*[round(x['cont'],5)for x in a if not x['feedback']],*[round(x['increment'],5)for y in (0,1)for x in a if x['feedback']==y],*[x['wins']for x in a if x['feedback']])
