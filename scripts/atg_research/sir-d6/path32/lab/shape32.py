from hold32 import *
features=['Total','Mask','Near','Diagonal','Count','Max','Large','Odd','Gradient','Center','SkewNear','SkewFar','Orientation','AxisNear','AxisSigned','AxisFar','Agreement','LastAlign','Radius','AtEdge','Visited','Step','Variation','XY']
def evaluate(save=True):
 ref={(q['i'],q['base']):q for q in tab32('hold')if q['online']=='0'}
 x=tab32('shape');lookup={(q['i'],q['base'],int(q['id'])):q for q in x}
 assert len(x)==len(lookup)==25*3*(1+len(features))
 out=[]
 for (i,label,k),q in lookup.items():
  if k<0:
   r=ref[i,label]
   assert q['digest']==r['digest']and q['payload']==r['payload']
   continue
  a=co[i];scale=100/int(a['bits'])
  delta=lambda j,m:(float(lookup[i,label,j][m])-float(q[m]))*scale
  out.append(dict(i=i,seq=a['seq'],qp=a['qp'],cfg=a['cfg'],base=label,field=features[k],id=k,increment=delta(0,'payload'),full=delta(-1,'payload'),nominal=delta(0,'nominal'),first=delta(0,'first_nominal')))
 report0=group32(out,'shape_points','increment full nominal first'.split(),['base','field','id'],'shape_summary',save)
 source=tab32('shape_detail')
 records={(q['i'],q['base'],int(q['id']),int(q['task'])):float(q['cost'])for q in source};data=[]
 for (i,label,k,t),cost in records.items():
  if k<0:continue
  a=co[i];s=100/int(a['bits'])
  data.append(dict(seq=a['seq'],cfg=a['cfg'],base=label,field=features[k],task=t,extra=(records[i,label,0,t]-cost)*s,full=(records[i,label,-1,t]-cost)*s))
 roles=report(data,['extra','full'],['base','field','task'])
 for q in report0:
  v=next((x for x in roles if x['field']==q['field']and x['cfg']==q['cfg']and x['base']==q['base']),None)
  assert v is not None
  assert abs(q['nominal']-sum(r['extra']for r in roles if all(r[x]==q[x]for x in ['field','cfg','base'])))<1.e-8
 if save:save32('shape_tasks',roles)
 else:assert tab32('shape_tasks')==[{k:str(v)for k,v in y.items()}for y in roles]
 return report0
if __name__=='__main__':
 t=evaluate()
 for (b,c),ls in by(t,lambda x:(x['base'],x['cfg'])).items():
  print(b,c,'coarse',round(ls[0]['full'],5),[(q['field'],round(q['increment'],5),round(q['nominal'],5))for q in sorted(ls,key=lambda x:-x['increment'])[:6]])

