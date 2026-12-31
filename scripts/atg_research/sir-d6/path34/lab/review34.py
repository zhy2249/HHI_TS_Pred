from thirtyfour import *
def hold34(save=True):
 rows=tab34('hold');out=[]
 ref={v['i']:v for v in tab34('share')if v['kind']=='0'}
 for (k,h,d,f),v in by(rows,lambda r:(r['kind'],r['path'],r['keep'],r['frac'])).items():
  assert len(v)==25 and all(a['n']==ref[a['i']]['n']for a in v)
  if k=='0':assert all(all(a[key]==ref[a['i']][key]for key in ref[a['i']])for a in v)
  def stats(cfg):
   z=[p for p in v if co[p['i']]['cfg']==cfg]
   def gain(r,key):return 100*(float(ref[r['i']][key])-float(r[key]))/int(co[r['i']]['bits'])
   def avg(key):return mean(mean(gain(a,key)for a in seq)for seq in by(z,lambda w:co[w['i']]['seq']).values())
   return [avg('payload'),avg('cost'),avg('first'),sum(gain(a,'payload')>0 for a in z),sum(int(q['reads'])+int(q['writes'])for q in z)]
  a=stats('LB');b=stats('RA')
  out.append(dict(kind=k,path=h,keep=d,frac=f,lb=a[0],ra=b[0],lbfee=a[1],rafee=b[1],lbstart=a[2],rastart=b[2],wins=a[3]+b[3],clamp=a[4]+b[4]))
 if save:
  save34('hold_total',out)
  for q in sorted(out,key=lambda r:-min(r['lb'],r['ra']))[:7]:print(q['kind'],q['path'],q['keep'],q['frac'],round(q['lb'],6),round(q['ra'],6),q['wins'])
 assert tab34('hold_total')==[{k:str(v)for k,v in z.items()}for z in out]
if __name__=='__main__':hold34()
