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
def arch():
 y=get('candidates');banks0=idx(get('banks'),'index');v=get('summary');a=idx(v,'name','window','cfg')
 sizes=[];w0=[]
 for z in y:
  x=[parse(banks0[t,]['keys']) for t in z['units'].split()]
  union=set.union(*x);assert len(union)==int(z['tables'])
  count=cc.Counter(t for r in x for t in r)
  for t in sorted(union):
   w0.append(dict(family=z['family'],table=names[t],tasks=' '.join(str(j+1)for j in range(4)if t in x[j]),multiplicity=count[t],bits=8 if t<40 else 4))
  r=dict(family=z['family'],mode=z['id'],allocated=z['sizes'],summed=z['sum_local'],distinct=len(union),shared=sum(z>1 for z in count.values()),triple=sum(z==3 for z in count.values()),duplicate=int(z['sum_local'])-len(union),weight_B=z['weight_B'],history=z['trail'])
  for c in cfgs:
   t=a[z['name'],'main',c];r.update({c+'_'+s:t[s] for s in ('avg_per_n1','avg_per_regular','peak','bd','increment','wins')})
  sizes.append(r)
 write(tables/'resources.csv',sizes);write(tables/'membership.csv',w0)
def controls():
 probes=[];v=idx(get('points'),'name','case')
 for q in modes:
  if not q['parent']:continue
  for k,r in tests.items():
   a=v.get((q['name'],k))
   if not a or not a['matched']:continue
   z=(previous.get((k,q['parent'])) or sf[k,q['parent']])
   assert z['digest']==a['digest']
   probes.append(dict(case=k,window=r['window'],name=q['name'],parent=q['parent'],mode=q['id'],sps=q['sps'],ref_bits=z['bits'],bits=a['bits'],digest=z['digest']))
 write(tables/'proof.csv',probes)
 write(tables/'cases.csv',list(tests.values()))
if __name__=='__main__':bytask();arch();controls()
