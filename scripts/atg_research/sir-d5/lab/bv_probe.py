from bv_choose import *
def probe():
 d=devdata()
 tab=by(get('bv_probe'),lambda x:x['id']);r0=by(get('bv_full'),lambda x:x['id'])
 effects=[];gaps=[]
 for key in ['small','h','addr','full','memory_effect','address_effect','interaction']:
  samples={}
  for i,r in d.items():
   z=tab[i];den=int(r['bits']);assert len(z)==2
   value=lambda k:sum(float(v[k])for v in z)
   diff=value('full')-sum(float(v['c0'])for v in r0[i])
   if key=='small':gaps.append(dict(id=i,drift_bits=diff,drift_pp=100*diff/den))
   assert abs(diff)<.05 and abs(100*diff/den)<.00001
   assert abs(sum(float(v['original'])for v in r0[i])-value('old'))<.0001
   e={a:100*(value('old')-value(a))/den for a in ['small','h','addr','full']}
   e.update(memory_effect=e['full']-e['addr'],address_effect=e['full']-e['h'],interaction=e['full']-e['h']-e['addr']+e['small'])
   samples[i]=e[key]
  z,l,r=poolmean(samples,d);effects.append(dict(key=key,score=z,LB=l,RA=r,wins=sum(v>0 for v in samples.values())))
  print(key,round(z,5),round(l,5),round(r,5))
 save('bv_effects',effects);save('bv_drift',gaps)
if __name__=='__main__':probe()
