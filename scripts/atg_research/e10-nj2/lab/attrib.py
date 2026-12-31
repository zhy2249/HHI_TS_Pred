from rate import *
def bytask():
 data=get('points');v=idx(data,'name','case')
 by=idx(get('direct'),'trial','ref','window','cfg')
 unit=[]
 for a in get('parts'):
  d,c,u=a['window'],a['cfg'],a['solo']
  tmp=cc.defaultdict(list)
  for k,t in tests.items():
   if t['window']!=d or t['cfg']!=c:continue
   x=v[u,k]
   info=dict(qp=int(t['qp']),status='measured',test_record_status='pass',anchor_record_status='pass')
   info['test_rate_kbps']=(int(x['bits'])-int(x['header']))*int(t['fps'])/1000/int(t['frames'])
   info['anchor_rate_kbps']=float(t['ref_rate'])
   for tag in ['anchor','test']:
    for key in 'yuv':info[tag+'_psnr_'+key+'_db']=float(t[key])
   tmp[t['seq']].append(info)
  pk=[led.sequence_result(z)for z in tmp.values()];assert len(pk)==2 and all(t['status']=='complete'for t in pk)
  net=stats.mean(t['bd_611_pct']for t in pk);q=dict(**a,without_header=net)
  f=a['family'];j=int(a['task'])-1
  def key(mask):
   if mask==0:return 'Current'
   if mask==15:return f+'-ALL'
   if mask.bit_count()==3:k0='minus'+str((15^mask).bit_length())
   else:k0=''.join(str(i+1)for i in range(4)if mask>>i&1)
   return aliases.get(f+'-'+k0)
  def bd(mask):
   if mask==0:return 0
   t=by.get((key(mask),'Current',d,c))
   return float(t['bd_611_pct']) if t else None
  val=[bd(i)for i in range(16)]
  if None not in val:
   z=[(val[h|1<<j]-val[h],1/(4*math.comb(3,h.bit_count())))for h in range(16)if not h&(1<<j)]
   q.update(shapley_pp=sum(p*w for p,w in z),wins_of_8=sum(p<0 for p,w in z))
  else:q.update(shapley_pp='',wins_of_8='')
  unit.append(q)
 write(tables/'attribution.csv',unit)
 for k in {q['joint']for q in unit}:
  for c,d in itertools.product(cfgs,sets):
   z=[q for q in unit if q['joint']==k and q['cfg']==c and q['window']==d and q['shapley_pp']!='']
   if z:assert len(z)==4 and abs(sum(q['shapley_pp']for q in z)-float(by[k,'Current',d,c]['bd_611_pct']))<1e-7
if __name__=='__main__':bytask()
