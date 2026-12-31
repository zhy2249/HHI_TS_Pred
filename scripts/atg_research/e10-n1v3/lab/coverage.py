from params import *
def base():
 data=read('availability')
 report=[];foot=[]
 for c in cfgs:
  for s in ('BQMall','Johnny','all'):
   for j in [-1,0,1,2,3]:
    for bit in (1,2,4,8,16):
     r=[v for v in data if int(v['mask'])==bit and v['cfg']==c and (s=='all'or cat[v['case']]['sequence']==s)and(j<0 or v['kind']==str(j))]
     t=sum(int(q['events'])for q in r);b=sum(int(q['available'])for q in r)
     report.append(dict(cfg=c,seq=s,kind=j,target='全部'if j<0 else axes[j],branch=name(bit),hits=b,n=t,percent=100*b/t))
 for m0 in range(1,33):
  m=needs(m0);foot.append(dict(mask=m0,selected=name(m0),prerequisites=name(m),
  spatial=int(bool(m&1)),path=int(bool(m&2)),grid=int(bool(m&4)),motion=int(bool(m&8)),pixels=int(bool(m&8)),joint=int(bool(m&16)),
  grid_BQMall=(832//4)*(480//4) if m&4 else 0,grid_Johnny=(1280//4)*(720//4)if m&4 else 0))
 write(tables/'coverage.csv',report);write(tables/'depends.csv',foot)
def describe():
 recs=[];sources=[]
 for v in read('banks'):
  q=rd(models/v['model']);m=int(v['mask']);i=int(v['mode'])
  if i<33:
   flat=[(a,b)for t in q['forest']for a,b,k in t if a>=0]
   assert len(flat)+int(v['units'])==int(v['nodes'])-len(flat)
  else:
   flat=[(a,b)for t in q['rules']for a,b in zip(t['fields'],t['thresholds'])]
   assert len(flat)==int(v['units'])*6
  count=cc.Counter(feature(a)for a,b in flat)
  assert all(not owner or (m&owner)for owner in count)
  sources.append(dict(mode=i,method=v['method'],axis=v['axis'],head=v['head'],conditions=len(flat),distinct=len(set(flat)),**{name(k)if k else'B':count[k]for k in [0,1,2,4,8,16]}))
  for (idx,th),f in sorted(cc.Counter(flat).items()):
   recs.append(dict(mode=i,axis=v['axis'],source=name(feature(idx))if idx>=2 else 'B',field=idx,threshold=th,occurrences=f))
 write(tables/'used.csv',sources);write(tables/'tests.csv',recs)
def cost():
 raw=read('sources_work');all0=[];temps=[];rel=[];saved={}
 for c in cfgs:
  for i in range(1,65):
   m=mask(i);seg=[q for q in raw if q['cfg']==c and int(q['mode'])==i]
   assert len(seg)>0
   for tag in ('selected','reference'):
    group=[q for q in seg if int(q['active_mask'])&8]if tag=='reference' else [q for q in seg if (int(q['active_mask'])|32)&m]
    def score(r):return sum(float(q['cur_bits'])-float(q['trial_bits'])for q in r)
    n0=sum(int(q['bins'])for q in seg);hit=sum(int(q['bins'])for q in group)
    base=sum(float(q['cur_bits'])for q in group);saving=score(group)
    out0=dict(cfg=c,mode=i,method=prof(i),bins=n0,available=hit,coverage_pct=100*hit/n0,cur_bits=base,local_saved=saving,bits_per_hit=saving/hit,rate_delta_pct=-100*saving/base,other_saved=score(seg)-saving,all_saved=score(seg))
    (temps if tag=='reference'else all0).append(out0)
    if tag=='reference':saved[c,i]=out0
 for c in cfgs:
  for v in variants:
   for a,b in [(3,7),(3,11),(3,15),(7,15),(11,15),(15,31),(3,31),(1,3),(4,12),(8,12),(13,29)]:
    before=saved[c,num(v,a)];after=saved[c,num(v,b)]
    assert before['available']==after['available']
    rel.append(dict(cfg=c,variant=v,prior=name(a),after=name(b),enabled=after['local_saved']-before['local_saved'],unavailable=after['other_saved']-before['other_saved'],total=after['all_saved']-before['all_saved']))
 write(tables/'cost_available.csv',all0);write(tables/'temporal.csv',temps);write(tables/'temporal_delta.csv',rel)
if __name__=='__main__':
 base()
 if 'all'in sys.argv:describe();cost()
