from play import *
sys.path.insert(0,str(root/'ledger'))
import ts_results_ledger as led
panels=['main','hold','extra']
def calculate(name=''):
 values=(sum([rows(raw(k)/'points.csv')for k in tests if tests[k]['window']=='main'],[])if name else get('points'))
 idx0=idx(values,'name','case');win=['main']if name else panels
 seq=cc.defaultdict(list)
 for k,r in allcases.items():
  seq[r['window'],r['cfg'],r['seq']].append(k)
  idx0['Current',k]=dict(r,bits=r['ref_bits'],rate=r['ref_rate'],header=0,digest=r['source'])
 pre={};direct={};details=[];seqout=[]
 def curve(n,v,keys):
  k0=(n,v,tuple(keys))
  if k0 in pre:return pre[k0]
  d=[];wins=ties=0
  for k in keys:
   a=idx0[n,k];b=idx0[v,k];assert a['source']==b['source']==allcases[k]['source']
   x=dict(qp=int(a['qp']),status='measured',test_record_status='pass',anchor_record_status='pass')
   wins+=int(a['bits'])<int(b['bits']);ties+=int(a['bits'])==int(b['bits'])
   for tag,r in [('test',a),('anchor',b)]:
    x[tag+'_rate_kbps']=float(r['rate'])
    for ch in 'yuv':
     assert float(a[ch])==float(r[ch]);x[tag+'_psnr_'+ch+'_db']=float(r[ch])
   d.append(x)
  assert sorted(z['qp']for z in d)==[22,27,32,37]
  z=led.sequence_result(d);assert z['status']=='complete'and not z['imputed_points']
  v0=dict(**{t:z[t]for t in led.BD},wins=wins,ties=ties)
  pre[k0]=v0;return v0
 def comp(n,v,w,c):
  n=real(n);v=real(v);u=n,v,w,c
  if u in direct:return direct[u]
  keys=[a for a in seq if a[:2]==(w,c)]
  if not keys or any((x,k)not in idx0 for x in [n,v]for a in keys for k in seq[a]):return None
  items=[];base=dict(trial=n,ref=v,window=w,cfg=c)
  for a in keys:
   r=dict(**base,seq=a[2],**curve(n,v,seq[a]));items.append(r);seqout.append(r)
  x=dict(**base,**{t:stats.mean(y[t]for y in items)for t in led.BD},wins=sum(y['wins']for y in items),ties=sum(y['ties']for y in items),count=len(items))
  direct[u]=x;return x
 def bd(n,v,w,c):
  z=comp(n,v,w,c);return z['bd_611_pct']if z else ''
 sub=[];inc=[];scope=list(win)
 if not name:scope+=['later']
 for h in plan:
  s=h['name'];r=real(h['ref']);base=dict(id=h['id'],name=s,f=h['f'],role=h['role'],n=h['n'],weight_B=h['weight_B'],ref=r,choice=h['choice'])
  for w,c in itertools.product(scope,cfgs):
   a=comp(s,'Current',w,c);b=comp(s,r,w,c)
   base[w+c]=a['bd_611_pct']if a else'';base[w+c+'_delta']=b['bd_611_pct']if b else''
   if not a:continue
   details.append(dict(name=s,ref=r,window=w,cfg=c,mode=h['id'],**{k:a[k]for k in led.BD},increment=b['bd_611_pct']if b else'',wins=b['wins']if b else'',ties=b['ties']if b else''))
  if h['role']in ('single','aggregate'):print(s,h['n'],*[round(base['main'+c+suffix],5)for c in cfgs for suffix in ('','_delta')],flush=True)
  if h['role']=='single':
   f=int(h['f'])
   for v in ('S','K','M','Equal','Mask','Private','Fixed','Wide','WEqual','WPrivate','WMask','Free','FreeGate','FreeEq','FreeAlone','Rich','RichEq','RichAlone','RichGate','Limit','Small'):
    target=key(f,v)
    if target in links:
     for w,c in itertools.product(scope,cfgs):comp(s,target,w,c)
  if h['role']=='aggregate':
   sf=s.split('-')[1]
   for v in ('S','R','K','P','L','M'):
    for w,c in itertools.product(scope,cfgs):comp(s,v+'-'+sf,w,c)
  sub.append(base)
 for r in get('links'):
  if r['role']!='subset':continue
  f=int(r['f']);k=int(r['mask'])
  if k.bit_count()!=1:continue
  i=k.bit_length()-1;f0=r['variant'];task=key(f,f0);other=task+'.'+code(full(f)^k,f);u=r['alias']
  for w,c in itertools.product(scope,cfgs):
   a=bd(u,'Current',w,c)
   if a=='':continue
   old=key(f,'R')+'.'+str(i+1)
   inc.append(dict(f=f,variant=f0,part=i+1,label=parts[f][i],window=w,cfg=c,solo=real(u),joint=real(task),off=real(other),standalone=a,vs_old=bd(u,old,w,c),last=bd(task,other,w,c),drop=bd(other,task,w,c)))
 group=[]
 for v in sequence:
  for w,c in itertools.product(scope,cfgs):
   for g in groups:
    n=key(g,v);mix=v+'-5';minus=v+'-minus'+str(g);swap=v+'-swap'+str(g)
    o=dict(scene=v,f=g,window=w,cfg=c,solo=real(n),off=real(minus),standalone=bd(n,'Current',w,c),vs_old=bd(n,key(g,'R'),w,c),last=bd(mix,minus,w,c),drop=bd(minus,mix,w,c))
    for h in ('5','F'):o['in_'+h]=bd(swap+'_'+h,'R-'+h,w,c)if v!='R'else 0
    group.append(o)
   for g in [4,5]:comp(v+'-45',key(g,v),w,c)
   for h in ['5','6','F','M6','MF']:
    if v!='R' and v+'-only45_'+h in links:comp(v+'-'+h,v+'-only45_'+h,w,c)
 for entry,zs in [('overview',sub),('direct',list(direct.values())),('curves',seqout),('summary',details),('component',inc),('marginal',group)]:
  write(tables/(name+entry+'.csv'),zs)
 if name:return
 sets0={'LB7':['LB_BQMall_s64_f32','LB_BasketballDrill_s64_f32','LB_PartyScene_s320_f32','LB_KristenAndSara_s448_f32','LB_RaceHorsesC_s32_f32','LB_FourPeople_s96_f32','LB_Johnny_s64_f32'],'RAC':['RA_BQMall_s256_n33','RA_PartyScene_s96_n33','RA_RaceHorsesC_s128_n33','RA_BasketballDrill_s192_n33']}
 more=[]
 for h in plan:
  if h['role']=='subset'and h['variant']not in ('R','S','K','P','M'):continue
  u=h['name']
  for v in ('Current',real(h['ref'])):
   for code0,ls in sets0.items():
    pts=[curve(u,v,[a+'_q'+str(x)for x in [22,27,32,37]])for a in ls]
    more.append(dict(group=code0,trial=u,ref=v,count=len(pts),**{t:stats.mean(r[t]for r in pts)for t in led.BD},wins=sum(r['wins']for r in pts),ties=sum(r['ties']for r in pts)))
 write(tables/'pool.csv',more)
if __name__=='__main__':
 led.self_test();calculate('preview_'if 'preview'in sys.argv else'')
