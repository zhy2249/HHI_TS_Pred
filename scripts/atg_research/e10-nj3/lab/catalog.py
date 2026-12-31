from play import *
docs=d/'atg_e10_mixed';results=d/'results/atg_e10_mixed'
windows={'main':'主窗','hold':'补窗','extra':'追加窗','later':'扩展窗'}
priority0=['main','family','joint','child','other']
macro='JVET_BJUT_NJ3_MODE'
def measured():
 return sum((get('timing_'+n)for n in priority0 if(tables/('timing_'+n+'.csv')).exists()),[])
def describe(t):
 s=t['name'];g=int(t['f']);v=t['variant'];k=t['role']
 if k=='single':return '完全实验',titles[g]+'全部'
 if k=='subset':
  z=int(t['mask']);n=z.bit_count()
  what='单开'if n==1 else '去一'if n==ntag[g]-1 else '组合'
  return what,'＋'.join(x for i,x in enumerate(parts[g])if z>>i&1)
 if k=='aggregate':
  return '联合',dict(zip(('45','5','6','F','M6','MF'),('N4 和 N5','N2～N6','N1～N6','含 Q 的整模','N1 换 M30 的六项','N1 换 M30 的整模')))[s.split('-')[1]]
 if k=='drop':return '五族去一','N2～N6 去掉 N'+str(g)
 if k=='swap':return '单项回填',('原整模' if s.endswith('_F')else '原五族')+'只替换 N'+str(g)
 if k=='swap45':return '单项回填','在 N4＋N5 中只替换 N'+str(g)
 if k=='pair':
  return '两项回填',{'5':'原五族','6':'原六项','F':'原整模','MF':'原整模 N1 换 M30 后'}[s.split('_')[1]]+'只替换 N4、N5'
 raise KeyError(k)
def prepare():
 old=rows(G/'tables/register.csv');assert len(old)==1470
 oldnames={q['id']:q['number']for q in fd('all_catalog')}
 oldnames.update({t['name']:t['number']for t in rows(G/'tables/catalog.csv')if t['name']in ('M30-Six','M30-Full')})
 seen={t['id']for t in old};ctr=cc.Counter()
 for s in seen:
  x=re.fullmatch(r'(N[2-6]-\D)(\d+)',s)
  if x:ctr[x[1]]=max(ctr[x[1]],int(x[2]))
 nums={}
 for t in plan:
  u=t['name'];parent=t['parent']
  if parent in oldnames:nums[u]=oldnames[parent]
  elif t['role']not in ('single','subset'):nums[u]='NJ3-'+u
  else:
   category={'单开':'单','完全实验':'全','组合':'合','去一':'减'}[describe(t)[0]]
   k='N'+t['f']+'-'+category;ctr[k]+=1;nums[u]=k+f'{ctr[k]:02d}'
 assert len(set(nums.values()))==len(plan)
 tim=idx(measured(),'block','trial','ref','cfg')
 act=idx(get('activity'),'name','scope','cfg')
 rv=idx(get('overview'),'name')
 groups0=idx(get('extended'),'group','trial','ref')
 new=[];catalog=[];names0=[]
 for t in plan:
  s=t['name'];n=nums[s];w=t['variant'];g=int(t['f']);h=t['role']
  part,desc=describe(t)
  r=real(t['ref'])
  block=next((v for v in priority0 if (v,s,'Current','LB')in tim),'')
  fullid=nums[real(key(g,w))]if h in ('single','subset')else''
  nt=int(t['n'])+56*bool(int(t['scope1']))+150*int(t['Q'])
  amount=int(t['weight_B'])+1792*bool(int(t['scope1']))+5952*int(t['Q'])
  item=dict(number=n,id=t['id'],name=s,sps=t['sps'],category=part,scope=desc,family_id=fullid,baseline=nums[r],ref=r,role=h,choice=t['choice'],scope1=t['scope1'],Q=t['Q'],tables=nt,weight_B=amount,n26=t['n'],weight26_B=t['weight_B'],trail=t['trace'],timing=block)
  for a in windows:
   for c in cfgs:
    for suff in ('','_delta'):item[a+c+suff]=rv[s,][a+c+suff]
  for c in ('LBC','LBE','LB7','RAC'):
   for suff,x in [('', 'Current'),('_delta',r)]:item[c+suff]=groups0.get((c,s,x),{}).get('bd_611_pct','')
  for c in cfgs:
   for suffix,base in [('cpu','Current'),('ref_cpu',r),('old_cpu','old:'+r)]:
    item[c+'_'+suffix]=tim.get((block,s,base,c),{}).get('pct','')
   v=act.get((s,'main',c),{})
   for z in ['per_active','per_regular','peak']:item[c+'_'+z]=v.get(z,'')
  catalog.append(item)
  if n not in seen and h in ('single','subset'):
   new.append(dict(id=n,series='NJ3',role='完全实验'if h=='single'else'子实验',part=part,key='NJ3/'+t['id'],model=s,enabled=desc,review=nums[r],full=fullid,macro=macro,switch=t['id'],SPS=t['sps'],LB=item['mainLB'],RA=item['mainRA'],LB_CPU=item['LB_cpu'],RA_CPU=item['RA_cpu'],model_B='',notes=f'启用 {nt} 表，权值 {amount} B。'+(block or '无单独计时')))
  if t['parent']and h in ('single','subset'):assert n in seen
 assert len(seen)+len(new)==len({t['id']for t in old+new})
 write(tables/'catalog.csv',catalog);write(tables/'register.csv',old+new)
 write(tables/'switch.csv',[dict(**x,number=nums[x['actual']],status='模式名'if x['alias']==x['actual']else'别名')for x in get('links')])
 print('catalog',len(plan),'old/new/all',len(old),len(new),len(old+new))
 if (tables/'cpu.csv').exists():
  cpu=get('cpu');jitter=[]
  for st,c in itertools.product(priority0,cfgs):
   per=cc.defaultdict(list)
   for q in cpu:
    if q['block']==st and q['cfg']==c and q['round']!='0'and q['name']=='Current':per[q['case']].append(float(q['cpu']))
   z=[100*a/stats.median(z)for z in per.values()for a in z]
   qq=stats.quantiles(z,n=10,method='inclusive')
   jitter.append(dict(block=st,cfg=c,n=len(z),p10=qq[0],p90=qq[-1]))
  write(tables/'jitter.csv',jitter)
if __name__=='__main__':prepare()
