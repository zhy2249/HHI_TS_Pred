from base import *
panel=get('panel')
targets=get('targets')
def line(s,devOnly=False):
 left=get(s);dic=co.defaultdict(co.Counter);ag=co.Counter()
 for row in left:
  mid=int(row['cid']);r=panel[mid];a=targets[int(row['role'])]
  if devOnly and r['split']!='build':continue
  k=mid,row['model']
  d=dic[k]
  val=100*(float(row['old'])-float(row['cost']))/int(r['ref_bits'])
  for code in [a['unit'],'gain',a['key']]:d[code]+=val
  d['kl']+=100*float(row['kl'])/int(r['ref_bits'])
  d['base']+=100*(float(row['raw'])-float(row['old']))/int(r['ref_bits'])
  d['reads']+=int(row['reads'])/int(r['n'])
  d['n']+=int(row['n'])
  if a['unit']!='N09' or a['key']!='N09.5':d['active']+=val
  if a['key']in ['N09.5']or a['unit']in ['N04','N05']:d['combo']+=val
 for (mid,tag),x in dic.items():
  assert x['n']==int(panel[mid]['n']),(x['n'],mid)
  x['other']=x['gain']-x['combo']
 return dic
def quick(label):
 d=line(label)
 rows=[]
 for name,items in by(d,lambda k:k[1]).items():
  q=dict(plan=name)
  for cfg in ['LB','RA']:
   arr=[d[k]for k in items if panel[k[0]]['cfg']==cfg]
   if arr:
    for col in ['gain','active','combo','other','N09.5','kl','reads']:q[cfg+'_'+col]=mean(x[col]for x in arr)
    q[cfg+'_wins']=sum(x['gain']>1.e-9 for x in arr)
  rows.append(q)
  print(name,*[round(x,4) for k,x in q.items()if k[3:]in('gain','active','N09.5','reads')])
 save(label+'_summary',rows)
if __name__=='__main__':quick(sys.argv[1])
