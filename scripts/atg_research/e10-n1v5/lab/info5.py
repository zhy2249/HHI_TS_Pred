from registry import *
import numpy as np, math
fields=read('fields');D=len(fields)+1;cols={int(v['field']):int(v['col'])for v in fields}
def example(x,v):
 result=[]
 odds0=[tuple(map(int,v)) for v in re.findall(r'\{(\d+),(\d+)\}',(lab/'prefix.inc').read_text())]
 assert len(odds0)==97
 for i in (1,3,21,38,45):
  us=entry(i)[int(x[0]>=10)]
  records=[];s=us['bias']
  for t in us['tables']:
   a=sum((x[cols[f]]<=cut)<<j for j,(f,cut)in enumerate(t['tests']))
   weight=t['weights'][a];s+=weight*t['unit'];records.append([a,weight,t['unit']])
  g=min(384,max(0,s+194))//4
  p,q=odds0[g];u=(2*x[1]+1)*p;w=(1023-2*x[1])*q
  result.append(dict(mode=i,addr=records,bias=us['bias'],score=s,grid=g,p=p,q=q,row=512*u//(u+w)))
 return dict(observed=x,y=v,computed=result)
def tabusage():
 tags={int(v['field']):v['group']for v in fields};one=[];stats1=[]
 for i in [int(w['mode'])for w in read('models')]:
  a=entry(i)
  for z in a:
   f=cc.Counter();used=set()
   for k,t in enumerate(z['tables']):
    tests=t['tests'];used.update(tuple(x)for x in tests);f.update(j for j,u in tests)
   for j,v in f.most_common():
    one.append(dict(mode=i,method=name(i),axis=z['g'],field=j,group=tags[j],used=v,cuts=sum(f==j for f,u in used),expr=fields[cols[j]]['expression']))
   count0=cc.Counter(t['unit']for t in z['tables'])
   stats1.append(dict(mode=i,method=name(i),axis=z['g'],tables=len(z['tables']),conditions=sum(f.values()),predicates=len(used),fields=len(f),bias=z['bias'],step1=count0[1],step2=count0[2],step4=count0[4],step8=count0[8],step16=count0[16]))
 write(tables/'uses.csv',one);write(tables/'steps.csv',stats1)
def share():
 hits=[];detail=[]
 for c in cfgs:
  z0={i:np.zeros((26,64,3),dtype='int64')for i in (1,9,38,45)}
  for k in ev:
   if cat[k]['config']!=c:continue
   f=traces/k/'n1v5.dat'
   x=np.memmap(f,mode='r',dtype='<u2').reshape(-1,D)
   b=x[x[:,1]>=10,1:];t=np.searchsorted([16,21],b[:,0],side='right')
   for i,h in z0.items():
    for j,v in enumerate(entry(i)[1]['tables']):
     addr=np.zeros(len(t),dtype='int32')
     for n0,(z,w)in enumerate(v['tests']):
      addr|=(b[:,cols[z]]<=w).astype('int32')<<n0
     h[j]+=np.bincount(addr*3+t,minlength=192).reshape(64,3)
  for i,h in z0.items():
   for floor in (1,16):
    n=(h>=floor).sum(axis=2);scope=n>=2;total=h.sum()
    hits.append(dict(cfg=c,mode=i,method=name(i),min_hit=floor,capacity=26*64,observed=int((n>0).sum()),only_one=int((n==1).sum()),two=int((n==2).sum()),three=int((n==3).sum()),shared=int(scope.sum()),read=int(total),shared_read_pct=100*int(h[scope].sum())/int(total)))
    for j in range(26):
     detail.append(dict(cfg=c,mode=i,method=name(i),min_hit=floor,table=j,used=int((n[j]>0).sum()),shared=int(scope[j].sum()),read=int(h[j].sum()),shared_read_pct=100*int(h[j,scope[j]].sum())/int(h[j].sum())))
 write(tables/'shared.csv',hits);write(tables/'shared_detail.csv',detail)
 k=ev[2];x=np.memmap(traces/k/'n1v5.dat',mode='r',dtype='<u2').reshape(-1,D)
 for n in range(25):
  if x[n,1]<10:
   num=example(x[n,1:].astype(int).tolist(),int(x[n,0]))
   if len({v['row']for v in num['computed']})>=4:break
 put(meta/'example.json',dict(case=k,zero_based=n,**num))
def data():
 release=ix(read('release'),'dir')
 checks=ix(read('models'),'mode')
 snap=ix(read('points'),'case','mode')
 exts=ix(rows(er/'tables/points.csv'),'case','method')
 seq=[];binaries=[];ranges=[]
 for k in ev:
  ref=exts[k,'R0_G3_N1']
  assert ref['digest']==sha(stream(-2,k))
  seq.append(dict(case=k,stream=ref['digest'],identity=ref['code'],reference=ref['source']))
  for i in refs:
   out=exts[k,refs[i]];t=snap[k,str(i)]
   assert t['bits']==out['bits']and t['reference']==out['source']
   assert out['code']==hex(tags[i])
 for i in [-3,-2,-1,0,*deliveries,*range(1,51)]:
  exe=app(i);text,data,bss=map(int,subprocess.check_output(['size',exe]).decode().splitlines()[1].split()[:3])
  dig=sha(exe)
  if i in deliveries:assert dig==release[name(i),]['DecoderApp']
  if i>0:assert dig==rd(exe.parent/'complete.json')['decoder']
  s=subprocess.check_output(['nm','-S','-C',exe]).decode()
  def symbol(key):
   return sum(int(q.split()[1],16)for q in s.splitlines()if key in q)
  score=symbol(' T e10::State::additive(');table=symbol('::v5table');odds=symbol('::oddsRatio')
  if actual(i)>0:
   q=checks[str(actual(i)),]
   assert table==int(q['weight_B'])and odds==388 and score
  binaries.append(dict(mode=i,method=name(i),sha=dig,bytes=exe.stat().st_size,text=text,data=data,bss=bss,scorer_text=score,tables_symbol=table,odds_symbol=odds))
 write(tables/'m1streams.csv',seq);write(tables/'binaries.csv',binaries)
 for q in read('release'):
  f=pub/q['package']
  assert sha(f)==q['src']
  with zipfile.ZipFile(f)as arc:
   assert len(arc.namelist())==373 and not arc.testzip()
   for k in arc.namelist():
    b=arc.read(k);sig=hashlib.sha256(b).hexdigest()
    if k.endswith('E10Models.inl'):assert sig==q['score']
    else:assert sig==sha(proj/k)
    p0=src.parent/k
    if not p0.exists()or sig!=sha(p0):ranges.append(dict(package=f.name,path=k,bytes=len(b),sha=sig,base=sha(p0)if p0.exists()else'new'))
 write(tables/'changes.csv',ranges)
 sources=rows(d/'results/atg_e10_mixed/partition.csv')
 passed={q['case']:q['sha256']for q in sources if q['role']=='fit'}
 assert len(passed)==32
 for group0,expected in [('extra_points',True),('hold_points',False),('points',False)]:
  for t in read(group0):assert (t['reference']in passed.values())==expected
 write(tables/'bvi_sources.csv',rows(er/'tables/bvi_sources.csv'))
 assert len(read('native'))==20 and len(read('recon'))==52 and len(read('reject'))==7
 for h in read('native'):
  w=root/'tests'/h['cfg']/('g'+h['mode'])
  assert sha(w/'dec.yuv')==h['recon']==sha(w/'enc.yuv')and sha(w/'v.bin')==h['stream']
  if h['cfg']=='RA':assert (w/'cra.yuv').read_bytes()==(w/'dec.yuv').read_bytes()[32*128*128*3:]
  elif int(h['mode']):assert sha(w/'analyser.yuv')==h['recon']
def diagnose():
 a=read('cost');z=[]
 for c in cfgs:
  q=[v for v in a if v['cfg']==c]
  for j in range(4):
   ids=cc.defaultdict(list)
   for v in q:
    if int(v['kind'])==j:ids[int(v['mask'])].append(v)
   for i in ids:
    ar=ids[i];p=dict(cfg=c,mode=i,method=name(i),syntax=['SplitFlag','QT','HV','BT_TT'][j]);n=sum(int(t['regular'])for t in ar)
    cost=lambda k:sum(float(t['range_cost'])for t in ids[k])
    z.append(dict(**p,count=n,changed=sum(int(t['change'])for t in ar),current=cost(0),trial=cost(i),vs_cur_bits=cost(0)-cost(i),vs_m1_bits=cost(1)-cost(i),vs_r1_bits=cost(3)-cost(i),checks=sum(int(t['tests'])for t in ar),reads=sum(int(t['score_reads'])for t in ar),max_checks=max(int(t['max_checks'])for t in ar)))
 write(tables/'stages.csv',z)
 q=[]
 for c in cfgs:
  regs=sum(int(t['reg_total'])for t in a if t['cfg']==c and t['kind']=='0' and t['mask']=='0')
  for i in range(1,51):
   v=[x for x in z if x['cfg']==c and x['mode']==i];n=sum(x['count']for x in v)
   check=sum(x['checks']for x in v);score=sum(x['reads']for x in v)
   q.append(dict(cfg=c,mode=i,method=name(i),regular=regs,split=n,sf=v[0]['count'],ratio=100*n/regs,threshold_per_regular=check/regs,lut_per_regular=score/regs,threshold_per_split=check/n,lut_per_split=score/n,peak=max(x['max_checks']for x in v),vs_m1_sf=v[0]['vs_m1_bits'],vs_m1_type=sum(x['vs_m1_bits'] for x in v[1:]),vs_m1_all=sum(x['vs_m1_bits']for x in v)))
 write(tables/'operations.csv',q)
if __name__=='__main__':
 tabusage();diagnose();share();data();log('verified')

