from dataset import *
def rows(k):return read(out/f'{k}.csv')
def mean(x,f):return float(np.mean([float(q[f]) for q in x]))
def num(x,f):return int(sum(float(q[f])for q in x))
def in0(z,l):return [r for r in z if int(r['i'])in l]
def corr():
 T=rows('raw')
 a=[]
 for name in dict.fromkeys(r['method']for r in T):
  x=[r for r in T if r['method']==name];pooled=sum(bits(int(r['i']))*float(r['net']) for r in x)/sum(bits(int(r['i']))for r in x)
  a.append(dict(rule=name,**{k:mean(x,k)for k in ['net','net24','early','later','debit','D','R','plus','minus','moveL','sameword','search','forcedloss']},pooled=pooled,**{k:num(x,k)for k in ['tu','flags','active','seven','six','cross','priceUp']}))
 write('main',a)
 r=[]
 for x in a:
  name=x['rule'];print(name,np.round([x[k]for k in ['net','net24','pooled','debit','search','sameword']],5))
 z=rows('menu')
 for tag in ['S','T','C','K','O']:
  for gate in range(6):
   q=[e for e in z if int(e['gate'])==gate and e['tag']==tag]
   ng=lambda sets,t:[p for p in q if p['fold']in sets and int(p['inside'])==t]
   t=ng(['0123'],1);v=ng(['01','23'],0);u=ng(['02','13'],0)
   r.append(dict(tag=tag,gate=gate,rule=t[0]['rule'],same=mean(t,'gain'),unlabeled=mean(t,'constant'),title=mean(v,'gain'),qp=mean(u,'gain'),free=mean(t,'ideal'),titlemin=min(float(c['gain'])for c in v)))
 write('cross',r)
 print([x for x in r if x['tag']=='T'and x['gate']==0])
def horizons():
 R=rows('reach');Q=rows('reprice');L=rows('celllimit');A=rows('grade'); P=rows('small_points')
 t=[];u=[];v=[]
 for group,ii in split().items():
  r=in0(R,ii);s=in0(L,ii);l=in0(P,ii)
  t.append(dict(pool=group,tu=num(r,'tu'),subset=num(r,'path'),positions=num(r,'span'),wide=num(r,'active'),widePos=num(r,'positions'),active=num(r,'slots'),large=num(r,'nonzero'),rate=mean(r,'prop'),growth=mean(r,'increase'),localcap=mean(s,'integer')if s else '',both=mean(s,'both')if s else '',maxExposure=mean(r,'carrierCap')))
  for view in (0,1):
   a=[r0 for r0 in in0(A,ii)if r0['name']=='T32'and r0['price']=='old'and r0['branch']=='free' and int(r0['view'])==view]
   if not a:continue
   x=[r0 for r0 in in0(Q,ii)if int(r0['view'])==view and r0['name']=='tri']
   small=[r0 for r0 in l if r0['rule']=='tri'and r0['part']=='all']
   v.append(dict(pool=group,view=view,n=len(a),net=mean(a,'gain'),after=mean(a,'post') if view else '',fees=mean(a,'charge'),paid=mean(a,'gain')-np.mean([(2400 if row(int(r0['i']))['cfg']=='LB'else 4800)/bits(int(r0['i']))for r0 in a]),wins=sum(float(r0['gain'])>0 for r0 in a),first=mean(a,'first'),later=mean(a,'later'),tri=mean(x,'net'),triSame=mean(x,'fixed'),triChanges=num(x,'changed'),triCheck=mean(x,'post')if view else '',touched=num(small,'operated')if small else ''))
 print('reach')
 for x in t:
  if x['pool']in ['Q4','L26','LB8','LB21']:print(x)
 write('resource',t);write('compare',v)
 for x in v:
  if x['pool']in ['Q4','Q2','LB8','L26','RA5','LB21','Q6','RA1']:print(x['pool'],x['view'],np.round([x[k]for k in ['net','fees','paid','wins','triSame','tri','triChanges']],6))
def fit0():
 z=rows('fit');out1=[]
 for t in ['E','S','C','A','T','K','O']:
  for h in range(3):
   x=[r for r in z if r['tag']==t and int(r['band'])==h]
   take=lambda f,k:mean([v for v in x if v['train']in f and int(v['included'])==k],'gain')
   out1.append(dict(tag=t,level=h,common=take(['0123'],1),local=take(['0','1','2','3'],1),holdTitle=take(['01','23'],0),holdQP=take(['02','13'],0)))
 write('selector',out1)
 print('total receipt',num(read(data/'wide_inputs.csv'),'prices'),num(read(data/'orbit_inputs.csv'),'items'))
def refs():
 a=read(data/'costs.csv');t=[]
 for j,r in enumerate(a):
  c=rows('reach')[j];x=next(y for y in rows('raw') if y['method']=='T32' and int(y['i'])==j)
  y=float(r['dec']);z=float(r['enc'])
  t.append(dict(i=j,case=c['case'],timeEnc=z,timeDec=y,scaled=x['active'],flags=x['flags'],eligible=c['active'],newRateTrials=x['priceUp'],encPerEligible_us=z*2e4/int(c['active']),decPerEligible_us=y*2e4/int(c['active']),decPerCoeff_ns=y*2e7/int(c['nonzero']),encPerTrial_us=z*2e4/int(x['priceUp'])))
 write('cost',t)
if __name__=='__main__':corr();horizons();fit0();refs()
