from thirtyfour import *
def stats(save=True):
 ns=['Slim30']+[t['label']for t in tab34('arms')]
 rr=by(tab34('int'),lambda x:x['i']);out=[]
 ref={v['i']:v for v in tab30('integer')if v['label']=='Slim30'}
 assert len(rr)==25
 for i,w in rr.items():
  m=co[i]
  assert len(w)==13 and w[0]['digest']==ref[i]['digest']and w[0]['payload']==ref[i]['payload']
  for j,r in enumerate(w):
   assert int(r['arm'])==j
   out.append(dict(i=i,label=ns[j],cfg=m['cfg'],seq=m['seq'],qp=m['qp'],**{k:100*(float(w[0][k])-float(r[k]))/int(m['bits'])for k in ['nominal','payload','first']}))
 summary=[]
 for (k,c),u in by(out,lambda x:(x['label'],x['cfg'])).items():
  panel=by(u,lambda q:q['seq'])
  def avg(i):return mean(mean(z[i]for z in g)for g in panel.values())
  b=[mean(t['payload']for t in g)for g in panel.values()]
  summary.append(dict(label=k,cfg=c,n=len(u),payload=avg('payload'),nominal=avg('nominal'),first=avg('first'),wins=sum(x['payload']>0 for x in u),lo=min(b),hi=max(b),pooled=sum(z['payload']*int(co[z['i']]['bits'])for z in u)/sum(int(co[z['i']]['bits'])for z in u)))
 for k,rows in [('node_points',out),('node_total',summary)]:
  if save:save34(k,rows)
  assert tab34(k)==[{t:str(v)for t,v in z.items()}for z in rows]
 if save:
  for k,v in by(summary,lambda u:u['label']).items():print(k,*['%s %.5f %.5f %s/%s'%(q['cfg'],q['payload'],q['nominal'],q['wins'],q['n']) for q in v])
if __name__=='__main__':stats()
