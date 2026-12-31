from core import *
def load(z):return [{k:float(x)if k not in ('pool','pick','part','title')else x for k,x in r.items()}for r in read(out/(z+'.csv'))]
def gettime():
 path=data/'costs.csv'
 if not path.exists():
  d=P(os.environ['S'])/'results/atg_tq7'
  t=[]
  for i in range(4):
   r=Q(i);h=next(a for a in read(d/'fullres_signals.csv')if a['method']=='Current'and a['key']==r['case'])
   assert h['stream']==r['stream']and h['bits']==r['totalBits']
   b=min(float(a['cpu'])for a in read(d/'decode_medians.csv')if a['key']==r['case']and a['mode']=='Current')
   t.append(dict(i=i,enc=h['cpu_s'],dec=b,stream=h['stream']))
  write('costs',t,data)
 return read(path)
def select(r):return r['W']==12 and r['N']==4 and r['KL']==1 and r['beam']==0 and r['window']==0 and r['pick']=='first'
def group(a,z):
 return [r for r in a if r['pool']==z and select(r)]
def avg(a,k):return np.mean([x[k]for x in a])
T=load('test');F=load('frames');S=load('stability');B=load('budget')
def report():
 z=[];timing=gettime();cost=[]
 for p in ['B','D','P4','P8','B2','A','G2','G4','H2','H4','H8','H-1','priority']:
  a=group(B if p.startswith('H') or p=='priority'else T,p)
  assert len(a)==6
  for tag,ii in [('six',range(6)),('dev',range(4)),('other',[4,5]),('C',[0,1,4]),('E',[2,3,5])]:
   x=[t for t in a if t['i'] in ii];u=[t for t in group(F,p) if t['i'] in ii and t['fr']==0]
   f=avg(u,'savePct')if u else ''
   m=sum(r['save']for r in x);n=sum(int(Q(i)['totalBits'])for i in ii)
   k=avg(x,'savePct')
   z.append(dict(pool=p,split=tag,average=k,pooled=100*m/n,first=f,other=k-f if u else '',headroom=(k-.2)/avg([dict(t,sw=t['changed']*100/int(Q(int(t['i']))['totalBits']))for t in x],'sw') if m>0 else '',extra=np.mean([v['visits']/v['n']-1 for v in x])if p!='priority' else 0,**{d:avg(x,d)for d in ['grossPct','DPct','RPct','blocksPct','rolePct','oldPct']},save=m,hidden=sum(r['gross']for r in x),switched=sum(r['changed']for r in x)))
  for i in range(4):
   r=next(t for t in a if t['i']==i);n=r['n'];enc=float(timing[i]['enc']);dec=float(timing[i]['dec'])
   cost.append(dict(i=i,pool=p,n=n,enc=enc,dec=dec,allowedEncPerTU_us=enc*2e4/n,allowedDecPerTU_us=dec*2e4/n,changes=r['changed'],extraPrices=max(0,r['visits']-n),transitions=r['work'],allowedNsPerTransition=enc*2e7/r['work']if r['work']else '',maxTU=int(np.bincount(np.load(data/f'epq{i}.npy')[:,0]).max())))
 write('summary',z);write('deadline',cost)
 for h in z:
  if h['split']=='six':
   print(h['pool'],*[round(h[k],5)if h[k]!=''else'-'for k in 'average pooled first other headroom extra grossPct DPct RPct blocksPct rolePct oldPct save hidden switched'.split()])
 a=[]
 for k in ['B','D']:
  for t in [0,32,64,128,256,512]:
   y=[v for v in T if v['pool']==k and v['W']==12 and v['KL']==1 and v['pick']=='first' and v['window']==t and v['beam']==0]
   a.append(dict(pool=k,exp='length',x=t,y=avg(y,'savePct'),ops=avg(y,'work'),extra=avg(y,'blocksPct')))
  for u in [1,4,6,8,10,12]:
   y=[v for v in T if v['pool']==k and v['W']==u and v['KL']==1 and v['pick']=='first' and v['window']==0 and v['beam']==0]
   a.append(dict(pool=k,exp='width',x=u,y=avg(y,'savePct'),ops=avg(y,'work'),extra=avg(y,'blocksPct')))
  for b in [32,64,128,256,0]:
   y=[v for v in T if v['pool']==k and v['W']==12 and v['KL']==1 and v['pick']=='first' and v['window']==0 and v['beam']==b]
   a.append(dict(pool=k,exp='beam',x=b,y=avg(y,'savePct'),ops=avg(y,'work'),extra=avg(y,'blocksPct')))
  print(k,np.round([x['y']for x in a if x['pool']==k],5))
 write('stress',a)
 print('random',*[round(avg([v for v in S if v['trial']==k],'savePct'),6)for k in [-1,*range(1,9)]])
 for p in ['B','D']:
  print(p,'first',[(int(r['i']),round(r['savePct'],6))for r in group(F,p)if r['fr']==0])
 print('fair', [(k,round(avg([r for r in load('fair')if r['part']=='all'],k),6))for k in ['base','freek1','freek3','freek6','freecap','abcap','endcap','lowcap','heldcap','lastcap','endk1']])
if __name__=='__main__':report()
