from analysis import *
def verify():
 names=['lift','skip','both','flat'];r=idx(get('changes_check'),'plan','rule','cid')
 checks=get('check_lift')
 err=[]
 assert len(r)==len(checks)==2048
 for z in checks:
  v=r[z['model'],names[int(z['alias'])],z['cid']]
  assert int(z['total'])==float(v['n'])and int(z['moves'])==float(v['moves'])and int(z['active'])==float(v['enabled'])
  err.append(abs(float(z['cost'])-float(v['after'])))
  err.append(abs(float(z['saved'])-float(v['gain'])))
 assert max(err)<1e-6
 print('checked 2048 pairs, max error',max(err))
 combined=co.defaultdict(list)
 for p0 in r.values():
  k=cases[int(p0['cid'])];cfg=k['cfg'];w=k['window']
  for scope in (['both',w]if w in ['main','extra']else [])+k['pools'].split():
   combined[p0['plan'],p0['rule'],scope,cfg].append(dict(active=int(float(p0['enabled'])),n=int(float(p0['n'])),moved=int(float(p0['moves'])),delta=100*float(p0['gain'])/int(k['ref_bits'])))
 save('lift_stats',[dict(base=base,kind=kind,sample=scope,cfg=cfg,points=len(xx),better=sum(z['delta']>0 for z in xx),change=mean(z['delta']for z in xx),coverage=100*sum(z['active']for z in xx)/sum(z['n']for z in xx),moved=100*sum(z['moved']for z in xx)/sum(z['n']for z in xx))for (base,kind,scope,cfg),xx in combined.items()])
 x=get('fixture')[0];q=list(map(int,x['addresses'].split()));u=int(x['raw']);y=int(x['bit'])
 results=[];items=[]
 assert simple(4,21)=='q7<=1'and not(q[3]&8)
 for n in ['tI_F8','F2_6','P1_6']:
  f=[v for v in pointer(models/(n+'.json'))if v['g']==4];total=0
  for v in f:
   j=v['j'];b,coef,_=T[4,j];sel=q[j];s=int(direct(v)[sel]);total+=b+coef[0]*s
   items.append(dict(model=n,index=j,address=sel,tag=v['k'],label=int(C[v['k'],sel]),bias=b,coefficient=coef[0],reading=s,running=total))
  clip=max(-64,min(64,total));a=3*clip;z=(a+8)//16;after=total+z
  fmt=lambda x:int(np.clip((x+194)//4,0,96))
  pa=float(prob(u,total));pb=float(prob(u,after))
  results.append(dict(model=n,raw=u,truth=y,skip=1,score=total,clipped=clip,delta=z,after=after,bin0=fmt(total),bin1=fmt(after),row0=int(512*pa),row1=int(512*pb),old=-math.log2(pa if y else 1-pa),new=-math.log2(pb if y else 1-pb)))
 save('example',results);save('steps',items)
 def safe(s):
  u=idx(get(s),'model','part','cfg','sample')
  return u
 z=safe('gains');ct=[]
 for n in ['tI_F8','F1_6','P1_6','F2_6']:
  for v in ['auto','safe','W','T3','skip','split','offset','partial','bit']:
   for c in ['LB','RA']:
    for part in ['N02','N07','pair']:
     a=z[n,part,c,'both'];b=z[n+'-'+v,part,c,'both'];tr=z[old+'-'+v,part,c,'both'];x=float(a['increment']);y=float(b['increment']);p=float(tr['increment'])
     ct.append(dict(base=n,rule=v,cfg=c,part=part,base_gain=a['parent'],approx=x,added=y-x,net=y,teacher_added=p,interaction=y-x-p))
 save('factorial',ct)
 a=get('support')
 countrows=idx(get('scorecard'),'model','part','cfg')
 for row in get('previous'):
  if row['model']in ['cX14','cY11','rH25_18',old]:
   assert abs(float(row['retained'])-float(countrows[row['model'],'pair',row['cfg']]['ret']))<1e-8
 for tag in [old,'cX14','cY11','rH25_18','P1_6-auto','F1_6-auto','F2_6-safe','tI_F8-skip']:
  for c in ['LB','RA']:
   a,b,r0=[countrows[tag,role,c]for role in ['N07','N02','pair']]
   assert abs(float(a['saving'])+float(b['saving'])-float(r0['saving']))<1e-10
def prior():
 # A cross-check of the two affected directions against the preceding report.
 d=idx(get('scorecard'),'model','part','cfg')
 rows=[]
 for x in get('d2_audit'):
  q=d[x['method'],x['id'],x['cfg']]
  dx=float(q['saving'])-float(x['saving'])
  rows.append(dict(model=x['method'],part=x['id'],cfg=x['cfg'],now=q['saving'],past=x['saving'],delta=dx))
  assert abs(dx)<1e-9
 save('d2_check',rows)
if __name__=='__main__':verify();prior()
