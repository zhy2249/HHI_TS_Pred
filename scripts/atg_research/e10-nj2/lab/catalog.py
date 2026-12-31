from play import *
docs=d/'atg_e10_mixed';results=d/'results/atg_e10_mixed'
panel={'main':'主窗','hold':'补窗','extra':'追加窗'}
topic=['是否划分','四叉划分','水平或垂直','二叉或三叉']
groups=['R','H','Pr','M26','M28','M30','M32','M34','M36','PrM','Hist','Private','Equal','Mask','Pooled','Solo','Rear','Focus','C0','C1','C2','Fast','Wide','Tight','RefU']
stages=('main','joint','rear','single','integration')
meaning={q['name']:q['what']for q in get('design')};meaning.update(R='原组三 R1',H='NJ1 高收益版',Pr='NJ1 均衡版')
def prepdata():
 v=idx(get('points'),'name','case');ref=idx(get('summary'),'name','window','cfg')
 prev0=idx(prev('points'),'name','case')
 earlier=[]
 for (h,k),q in v.items():
  if q['matched']:
   x=prev0[q['matched'],k]
   assert all(x[g]==q[g] for g in ['digest','bits','source','s','q','h','b','peak'])
   earlier.append(dict(name=h,previous=q['matched'],case=k,bits=q['bits'],stream=q['digest'],source=q['source']))
 write(tables/'identity.csv',earlier)
 measures=[];tbls=[];rows0=idx(get('dictionaries'),'tag');allm=idx(get('modes'),'name')
 for q in get('candidates'):
  if q['label']=='Signed':continue
  n=q['label'];u=q['name']
  banks=q['banks'].split();tmap=[resources(b,j)for j,b in enumerate(banks)]
  r0=set.union(*(set(t)for t in tmap))
  assert len(r0)==int(q['tables'])
  counts=cc.Counter(a for x in tmap for a in x)
  for key in sorted(r0):
   tbls.append(dict(family=n,row=key,syntax=' '.join(str(j+1)for j,r in enumerate(tmap)if key in r),count=counts[key],source=next(d0[key][2] for d0 in tmap if key in d0)))
  k0=dict(family=n,mode=q['id'],S=banks[0],M=banks[1],per_task=q['sizes'],first=len(tmap[0]),secondary=len(set.union(*(set(t)for t in tmap[1:]))),n=len(r0),shared=q['shared'],triple=q['triple'],weight_B=q['weight_B'],history=q['trail'],A=q['A'],B=q['B'],C=q['C'])
  if not n in ('R','H','Pr','C2','Rear','Focus','PrM'):k0['control_est_B']=math.ceil((15*k0['first']+24*k0['secondary'])/8)
  else:k0['control_est_B']=''
  for c in cfgs:
   a=ref[u,'main',c]
   k0.update({c+'_'+k:a[k]for k in ['avg_per_n1','avg_per_regular','peak','bd','increment']})
  measures.append(k0)
 write(tables/'resources.csv',measures);write(tables/'membership.csv',tbls)
 # Explicitly report the denominator of the active secondary syntax stages.
 usage=[]
 for tag in groups:
  for part in ('1','minus1','ALL','2','3','4'):
   u=aliases[tag+'-'+part];q=tab[u,]
   for w,c in itertools.product(sets,cfgs):
    a=[r for r in get('capture')if r['role']==w and r['cfg']==c]
    cases=[v[u,q['case']]for q in a]
    ids=[j for j,h in enumerate(q['sizes'].split())if int(h)]
    num=sum(int(r[roles[j]])for r in a for j in ids)
    r0=sum(int(r[h])for r in cases for h in 'sqhb')
    usage.append(dict(family=tag,part=part,name=u,mode=q['id'],window=w,cfg=c,n=q['tables'],bytes=q['weight_B'],events=num,reads=r0,per_active=r0/num,per_regular=ref[u,w,c]['avg_per_regular'],peak=ref[u,w,c]['peak']))
 write(tables/'activity.csv',usage)
 audit=[]
 for tag in ['S09','K10']:
  assert sha(root/'work/rep'/tag)==sha(models/tag)
  audit.append(dict(tag=tag,bvi=sha(meta/'bvi.list'),before=sha(models/tag),after=sha(root/'work/rep'/tag)))
 write(tables/'pair_repeat.csv',audit)
def register():
 old=prev('register');oldnames={q['name']:q['number']for q in prev('catalog')}
 prior={q['id']for q in old};limits=cc.Counter()
 for k in prior:
  m=re.fullmatch(r'(N1-\D)(\d+)',k)
  if m:limits[m[1]]=max(limits[m[1]],int(m[2]))
 nums={}
 for z in modes:
  s=z['name'];parent=z['parent']
  if parent in oldnames:nums[s]=oldnames[parent]
  elif int(z['scope']):nums[s]='NJ2-'+s
  else:
   h='N1-'+dict(joint='全',drop='减',swap='对',single='单',pair='合')[z['role']]
   limits[h]+=1;nums[s]=h+f'{limits[h]:02d}'
 assert len(nums)==len(set(nums.values()))
 times=idx(get('timing'),'block','trial','ref','cfg')if(tables/'timing.csv').exists()else{}
 direct=idx(get('direct'),'trial','ref','window','cfg')
 new=[];ct=[]
 for z in modes:
  s=z['name'];tag=z['family'];part=z['part'];anchor='ALL'if z['role']=='swap'else part
  r0=aliases['R-'+anchor];h0=aliases['H-'+anchor]
  block=next((k for k in stages if(k,s,'Current','LB')in times),'')
  x=dict(number=nums[s],**z,desc=meaning[tag],timing=block,ref_R=r0,ref_H=h0)
  for w,c in itertools.product(sets,cfgs):
   x[w+c]=direct[s,'Current',w,c]['bd_611_pct']
   for base0,head0 in [(r0,'R'),(h0,'H')]:x[w+c+'_'+head0]=direct.get((s,base0,w,c),{}).get('bd_611_pct','')
  for c in cfgs:x[c+'_cpu']=times.get((block,s,'Current',c),{}).get('pct','')
  ct.append(x)
  if nums[s]not in prior and not int(z['scope']):
   new.append(dict(id=nums[s],series='NJ2',role='完全实验'if z['role']=='joint'else'子实验',part=z['role'],key='NJ2/'+z['id'],model=s,enabled=z['sizes']+' 张，共 '+z['tables'],review=nums[r0],full=nums[tag+'-ALL'],macro='JVET_BJUT_NJ2_MODE',switch=z['id'],SPS=z['sps'],LB=x['mainLB'],RA=x['mainRA'],LB_CPU=x['LB_cpu'],RA_CPU=x['RA_cpu'],model_B='',notes='仅计 N1 权值。'+str(z['weight_B'])+' B。'+(block if block else '未独立计时')))
 assert len(old+new)==len({x['id']for x in old+new})
 write(tables/'catalog.csv',ct);write(tables/'register.csv',old+new)
 links=[dict(**t,number=nums[t['name']])for t in get('aliases')]
 write(tables/'links.csv',links)
 by=idx(ct,'name')
 tt=[]
 for n in groups:
  for part in ['1','2','3','4','minus1','ALL','Six','Full']:
   a=aliases[n+'-'+part];s=by[a,];r0=aliases['R-'+part];h0=aliases['H-'+part]
   t=dict(family=n,part=part,mode=s['id'],number=s['number'],actual=a,tables=s['tables'],weight_B=s['weight_B'],batch=s['timing'],LB_cpu=s['LB_cpu'],RA_cpu=s['RA_cpu'])
   for b,b0 in zip(('Current',r0,h0),('vsCur','vsR','vsH')):
    for w,c in itertools.product(sets,cfgs):t[b0+'_'+w+c]=direct.get((a,b,w,c),{}).get('bd_611_pct','')
   tt.append(t)
 write(tables/'key.csv',tt)
 print('register',len(old),len(new),len(old+new))
def jitter():
 v=get('cpu');out=[]
 for stage,c in itertools.product(stages,cfgs):
  rows0=cc.defaultdict(list)
  for q in v:
   if q['cfg']==c and q['block']==stage and q['round']!='0'and q['name']=='Current':rows0[q['case']].append(float(q['cpu']))
  z=[100*t/stats.median(x) for x in rows0.values()for t in x]
  k=stats.quantiles(z,n=10,method='inclusive')
  out.append(dict(stage=stage,cfg=c,n=len(z),p10=k[0],p90=k[-1]))
 write(tables/'jitter.csv',out)
if __name__=='__main__':
 if 'init'in sys.argv:prepdata()
 register()
 if (tables/'cpu.csv').exists():jitter()
