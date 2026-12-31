from twentyfour import *
def score(tag,save=True):
 a=tab24(tag);meta={v['id']:v for v in tab24('plane_cards')}
 d={r['i']:r for r in tab24('probe')if r['id']=='0'}
 rows=[]
 for i,g in by(a,lambda x:x['i']).items():
  ref=g[0];s=co[i]
  assert ref['digest']==d[i]['digest']and ref['cost']==d[i]['cost']and ref['payload']==d[i]['payload']and s['part']=='select'
  for v in g[1:]:
   cols=['id','f','rule','w','r']
   h={k:v[k]for k in cols};h.update(**{k:float(meta[v['f']][k])if k in ['proxy','alpha']else meta[v['f']][k]for k in ['kind','fields','prec','alpha','proxy']})
   met={z:100*(float(ref[z])-float(v[z]))/int(s['bits'])for z in ['cost','payload','head','first','coeff','opening']}
   rows.append(dict(**h,i=i,seq=s['seq'],cfg=s['cfg'],qp=s['qp'],rest=met['cost']-met['coeff'],**met))
 keys='id f rule w r kind fields prec alpha proxy'.split()
 roll=report(rows,'cost payload head first coeff opening rest'.split(),keys)
 if save:
  for k,g in by(roll,lambda x:x['id']).items():
   r=g[0]
   print(k,r['f'],r['rule']+r['w']+r['r'],*[round(q[h],5)for h in ('cost','payload')for q in g])
 for title,q in [(tag+'_points',rows),(tag+'_summary',roll)]:
  if save:save24(title,q)
  else:assert tab24(title)==[{k:str(v)for k,v in row.items()}for row in q]
 return roll
if __name__=='__main__':
 for k in sys.argv[1:]:score(k)
