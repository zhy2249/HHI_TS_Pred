from twentyfive import *
def summarize(tag,write=True):
 d=tab25(tag);r=by(d,lambda z:z['i'])
 js={q['i']:q for q in tab25('sample_select')}
 p=[]
 for i,g in r.items():
  base=g[0];assert base['digest']==js[i]['digest']
  z=co[i]
  for x in g[1:]:
   assert x['n']==base['n']
   f=lambda k:100*(float(x[k])-float(base[k]))/int(z['bits'])
   p.append(dict(i=i,cfg=z['cfg'],seq=z['seq'],qp=z['qp'],model=x['model'],mode=x['mode'],payload=f('payload'),cost=f('cost'),first=f('first'),suffix=f('suffix'),terminal=f('terminal'),early=f('early'),outside=f('cost')-f('suffix')-f('early'),later=f('cost')-f('suffix')))
 roll=report(p,'payload cost first suffix terminal early outside later'.split(),['model','mode'])
 for key,q in [(tag+'_summary',roll),(tag+'_points',p)]:
  if write:save25(key,q)
  else:assert tab25(key)==[{a:str(b)for a,b in w.items()}for w in q]
 if write:
  for (k,m),v in by(roll,lambda q:(q['model'],q['mode'])).items():
   print(k,m,*[round(u[t],5) for t in ('payload','suffix','later')for u in v])
 return roll
if __name__=='__main__':
 for k in sys.argv[1:]:summarize(k)
