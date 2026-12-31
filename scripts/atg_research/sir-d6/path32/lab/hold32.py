from thirtytwo import *
def group32(rows,points,cols,keys,out,save):
 d=report(rows,cols,keys)
 for z in d:
  a=[r for r in rows if all(z[k]==r[k]for k in ['cfg',*keys])]
  z.update(win=sum(r['increment']>0 for r in a),tie=sum(r['increment']==0 for r in a),low=min(r['increment']for r in a),high=max(r['increment']for r in a))
 for key,v in [(points,rows),(out,d)]:
  if save:save32(key,v)
  else:assert tab32(key)==[{a:str(b)for a,b in z.items()}for z in v]
 return d
def analyze(save=True):
 prev={(z['i'],z['label']):z for z in tab31('select_actual')}
 for k,ls in [('Lean29',tab29('packed')),('Slim30',tab30('packed')),('Lite28',tab28('packed'))]:
  for r in ls:
   if r['label']==k:prev[r['i'],k]=r
 for r in tab30('qat'):
  if r['label']=='G2r3m15e6q8e4'and r['feedback']=='0':prev[r['i'],'Cold30']=r
 d={r['i']:r['digest']for r in tab28('latent_select')}
 v=tab32('hold');lookup={(z['i'],z['base'],int(z['online'])):z for z in v}
 assert len(lookup)==len(v)==800
 rows=[];names=['none','Tiny31','Pair31','Quad31']
 for (i,m,k),r in lookup.items():
  assert co[i]['part']=='select'and r['teacher']==d[i]
  if m=='Joint24'and not k:assert r['digest']==d[i]
  if m=='Current'or (not k and(i,m)in prev):
   b=prev[i,m if not k else names[k]]
   assert r['digest']==b['digest']and r['payload']==b['payload']
  f=100/int(co[i]['bits'])
  diff=lambda x,s,a:f*(float(lookup[i,x,s][a])-float(r[a]))
  inc=diff(m,0,'payload');base=diff('Current',0,'payload');full=diff('Slim30',0,'payload')
  first=diff(m,0,'first');nom=diff(m,0,'nominal')
  raw=f*(int(lookup[i,'Current',0]['payload'])-int(lookup[i,'Current',k]['payload']))
  rows.append(dict(i=i,cfg=co[i]['cfg'],seq=co[i]['seq'],qp=co[i]['qp'],base=m,online=names[k],total=base,vsLean=diff('Lean29',0,'payload'),vsSlim=full,increment=inc,first=first,later=inc-first,price=nom,overlap=raw-inc))
 return group32(rows,'hold_points','total vsLean vsSlim increment first later price overlap'.split(),['base','online'],'hold_summary',save)
if __name__=='__main__':
 v=analyze()
 for n,g in by(v,lambda z:z['base']).items():
  print('%9s'%n,*['%+.5f'%z['increment']for z in g if z['online']!='none'],*[q['win']for q in g if q['online']=='Quad31'])
 print('inc positive in percentage points relative to the given prior, LB then RA')

