from rate import *
def make():
 ds=get('points');sub=get('diagpoints');mac=get('diagnostics')
 src=idx(ds+sub,'name','case')
 keys=cc.defaultdict(list);windows=cc.defaultdict(list)
 for k,t in allcases.items():
  key0=k.rsplit('_q',1)[0];keys[key0].append(k)
  if key0 not in windows[t['window'],t['cfg']]:windows[t['window'],t['cfg']].append(key0)
  src['Current',k]=dict(t,bits=t['ref_bits'],rate=t['ref_rate'])
 l7=['LB_BQMall_s64_f32','LB_BasketballDrill_s64_f32','LB_PartyScene_s320_f32','LB_KristenAndSara_s448_f32','LB_RaceHorsesC_s32_f32','LB_FourPeople_s96_f32','LB_Johnny_s64_f32']
 rac=['RA_BQMall_s256_n33','RA_PartyScene_s96_n33','RA_RaceHorsesC_s128_n33','RA_BasketballDrill_s192_n33']
 sets0={'LBC':l7[:3]+[l7[4]],'LBE':[l7[3]]+l7[5:],'LB7':l7,'RAC':rac}
 cases=[]
 for k,r in allcases.items():
  a=key0=k.rsplit('_q',1)[0]
  if any(a in b for b in sets0.values()):assert ((a in l7)or(a in rac))
  cases.append(dict(**{t:r[t]for t in ['case','window','cfg','seq','qp','start','frames','ip','source','log','ref_bits','ref_rate','fps','y','u','v']},pools=' '.join(u for u,b in sets0.items()if a in b)))
 write(tables/'cases.csv',cases)
 @lru_cache(None)
 def curve(s,v,sl):
  zz=[];wins=ties=0
  for k in keys[sl]:
   t=dict(qp=int(allcases[k]['qp']),status='measured',test_record_status='pass',anchor_record_status='pass')
   for typ,n in [('test',s),('anchor',v)]:
    q=src[n,k];t[typ+'_rate_kbps']=float(q['rate'])
    for i in 'yuv':t[typ+'_psnr_'+i+'_db']=float(q[i])
   zz.append(t)
   a,b=int(src[s,k]['bits']),int(src[v,k]['bits']);wins+=a<b;ties+=a==b
  z=led.sequence_result(zz);assert z['status']=='complete'and not z['imputed_points']
  return dict(**{a:z[a]for a in led.BD},wins=wins,ties=ties)
 def calc(s,v,ls):
  q=[curve(real(s),real(v),sl)for sl in ls]
  return dict(**{a:stats.mean(y[a]for y in q)for a in led.BD},wins=sum(y['wins']for y in q),ties=sum(y['ties']for y in q))
 diagnostic=[];mac0=idx(mac,'base','kind')
 for q in mac:
  g=q['f'];label=q['base'];t=q['source'];pos=mac0[label,'locked']['source']
  anchors=dict(raw='Current',trained=label,locked=pos)
  for w,c in itertools.product(['main','hold'],cfgs):
   for role,ref in anchors.items():
    a=calc(t,ref,windows[w,c])
    diagnostic.append(dict(base=label,kind=q['kind'],trial=t,role=role,ref=ref,window=w,cfg=c,**a))
 write(tables/'factor.csv',diagnostic)
 choices=[]
 for g in priority:
  s=key(g,'S');r=key(g,'R')
  for i in range(ntag[g]):
   choices.append((s+'.'+str(i+1),r+'.'+str(i+1)))
   choices.append((s,s+'.'+code(full(g)^(1<<i),g)))
  for v in ['M','S','K','P','L','Fixed','Equal','Mask','Private','Free','W4','Rich','WEqual','WMask','FreeEq','Hist','Max','RichEq','Plain','Wide','Pack','LowPenalty']:
   if key(g,v) in links:choices.extend([(key(g,v),r),(key(g,v),s)])
  for name in ['S','M','P']:
   choices.extend([(name+'-5',name+'-minus'+str(g)),(name+'-swap'+str(g)+'_5','R-5'),(name+'-swap'+str(g)+'_F','R-F')])
 for name in sequence:
  a=name+'-45'
  choices.extend([(a,key(4,name)),(a,key(5,name)),(a,'R-45')])
  if name in ('S','M','K'):
   choices.extend([(a,name+'-only4_45'),(a,name+'-only5_45'),(name+'-only4_45','R-45'),(name+'-only5_45','R-45')])
  if name!='R':
   for q in ['5','6','F','MF']:
    choices.extend([(name+'-only45_'+q,'R-'+q),(name+'-'+q,name+'-only45_'+q)])
   choices.extend([(name+'-MF','R-F'),(name+'-M6','R-6'),(name+'-5','R-5'),(name+'-F','R-F')])
 for name in ['R','S','M']:
  for g in [4,5]:
   u=key(g,name)
   choices.extend([(u+'.12',u+'.1'),(u+'.12',u+'.2'),(u+'.12','Current')])
   if g==5:choices.extend([(u+'.123',u+'.12'),(u+'.123','Current'),(u,u+'.123')])
   else:choices.append((u,u+'.12'))
 choices+=[('S-45','M-45'),('N4-S','N4-WEqual'),('N5-S','N5-FreeEq'),('N5-S','N5-K'),('N5-P','N5-RichEq'),('N2-S','N2-Equal'),('N4-M','N4-Equal'),('N5-M','N5-Equal'),('N6-M','N6-Equal'),('N3-M','N3-Equal'),('N4-M','N4-Plain'),('N5-M','N5-Plain'),('N4-M','N4-Fixed'),('N5-M','N5-Fixed')]
 out=[]
 for s,v in dict.fromkeys((real(s),real(v))for s,v in choices):
  assert s in srcnames(ds)and v in srcnames(ds),(s,v)
  if s==v:continue
  domains=[(w,c,l)for (w,c),l in list(windows.items())]+[(n,n[:2],l)for n,l in sets0.items()]
  for w,c,l in domains:
   if any((x,k) not in src for key1 in l for k in keys[key1]for x in (s,v)):continue
   out.append(dict(trial=s,ref=v,range=w,cfg=c,n=len(l),**calc(s,v,l)))
 write(tables/'comparisons.csv',out)
 z=[]
 for r in plan:
  s=r['name'];v=real(r['ref'])
  if r['role']=='subset' and r['variant']not in ('R','S','M','K','P'):continue
  for x in ['Current',v]:
   for a,ls in sets0.items():
    z.append(dict(group=a,trial=s,ref=x,count=len(ls),**calc(s,x,ls)))
 orig=idx(get('pool'),'group','trial','ref')
 for t in z:
  if t['group']in ['LB7','RAC']:
   assert abs(t['bd_611_pct']-float(orig[t['group'],t['trial'],t['ref']]['bd_611_pct']))<1e-9
 write(tables/'extended.csv',z)
def srcnames(ds):
 if not hasattr(srcnames,'m'):srcnames.m={z['name']for z in ds}|{'Current'}
 return srcnames.m
if __name__=='__main__':make()
