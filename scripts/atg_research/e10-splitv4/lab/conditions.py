from export import *
def gather():
 totals=[];detail=[]
 for i in modes:
  file,q,prec=pick(i,0)
  if not prec:continue
  keys=cc.Counter(x for t in q['rules'] for x in zip(t['fields'],t['thresholds']))
  def cols(s):return sorted({a for a,b in keys if owner(a)==s})
  if i==227:assert cols('H')==[165]and cols('A')==[195]and cols('F')==[133,153,155,156]
  if i==221:assert cols('F')==[133,153,155,156]
  totals.append(dict(mode=i,model=prof(i),checks=6*q['n'],distinct=len(keys),redundant=6*q['n']-len(keys),**{f'{a}_columns':' '.join(map(str,cols(a)))for a in 'FHA'}))
  for (idx,threshold),count in sorted(keys.items()):
   detail.append(dict(mode=i,model=prof(i),group=owner(idx),field=idx,cut=threshold,uses=count))
 for c in range(10):
  for last in range(-1,2048):
   # The no-history code behaves like the lowest prior context for both retained cuts.
   code=0 if last<0 else max(0,min(255,32+last-c))
   for threshold in (59,60):
    assert (code<=threshold)==(min(max(0,last),38)<=threshold+c-32)
 return totals,detail
if __name__=='__main__':
 for f,a in zip(['sf_distinct','field_usage'],gather()):write(tables/(f+'.csv'),a)
