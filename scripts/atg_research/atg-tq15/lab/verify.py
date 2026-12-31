from dataset import *
def mask_test():
 u=np.array(list(it.product([-1,0,1],repeat=8)),dtype='i4')
 a=np.c_[0*u[:,0],u].reshape(-1,3,3)
 prod=lambda s:(s@s.transpose(0,2,1))@s
 p=prod(a)
 exact=sum(a[:,0,j]*a[:,k,j]*a[:,k,0]for k in (1,2)for j in (1,2))
 assert np.array_equal(p[:,0,0],exact)
 for h in it.product([-1,1],repeat=6):
  m=np.outer(h[:3],h[3:])
  assert np.array_equal(prod(a*m),p*m)
 return len(p)*64
def limit_test():
 rng=np.random.default_rng(8389)
 n=0
 for k in range(1,9):
  s=np.array(list(it.product([0,1],repeat=k)))
  for _ in range(256):
   d,j=rng.integers(-60,61,(2,k));s0=s@(-d);s1=s@(j-d)
   H=rng.integers(-20,31,len(s));H[0]=0
   u=max(s1+H)-max(s0+H)
   a=lambda x:x.clip(min=0).sum() if x.max()>0 else x.max()
   x,y=a(-d),a(j-d)
   assert x==s0[1:].max()and y==s1[1:].max()
   lo=max(j.clip(max=0).sum(),max(0,y-20)-max(0,x+30))
   hi=min(j.clip(min=0).sum(),max(0,y+30)-max(0,x-20))
   assert lo<=u<=hi;n+=1
 return n
def check():
 get=lambda t:read(out/(t+'.csv'))
 Q=[dict(x,cap=float(x['cap']),i=int(x['i']))for x in get('q')]
 for t in Q:
  assert abs(float(t['D'])+float(t['R'])-float(t['net']))<1e-11
 q=average(Q,'qmean',['scope','cap'],['n','records','hits','net','D','R','first','K','gain1','bothClose'])
 for r in q:
  if r['split']=='Q6'and r['scope']=='same':print(r['cap'],int(round(r['records']*6)),np.round([r[k]for k in ['net','D','R','hits','gain1','first','bothClose']],7))
 h={z['base']:z for z in read(data/'history.csv')};a=[];z=[]
 for j,v in enumerate(src()):
  i=int(v['i']);assert bits(i)==int(v['whole_bits'])
  g=get('integer')[j];r=get('work')[j];s=get('regret')[j]
  t=next(t for t in get('flip')if int(t['i'])==i and t['view']=='err')
  for x in [g,r,s,t]:assert int(x['i'])==i
  assert float(t['low'])<=float(t['reverseBest'])+1.e-9<=float(t['upper'])+2.e-9
  assert abs(float(s['post'])-float(g['test']))<1e-9
  assert abs(float(g['gross'])-float(g['paid'])-pct(i,int(g['n'])))<1.e-12
  assert int(g['n'])==int(g['one'])+int(g['two'])
  if v['stream_sha']in h:
   m=h[v['stream_sha']];assert m['case']==v['case']
   sec=(float(m['cpu0'])+float(m['cpu1']))/2
   ns=sec*.02*1e9;pixels=int(g['pixels'])
   a.append(dict(i=i,case=m['case'],oldCpu=sec,ms=ns*1e-6,tiles=r['tiles'],pixels=pixels,perTile=ns/int(r['tiles']),perSlot=ns/(int(r['tiles'])*64),perPixel=ns/pixels if pixels else ''))
  r8=next(t for t in get('r8')if int(t['i'])==i and t['tag']=='R8')
  assert int(r8['hits'])==int(r['written']) and int(t['blocks'])==int(r8['tus'])
  z.append(dict(i=i,case=v['case'],split=v['role'],bits=bits(i),tu=v['tu'],G8=g['paid'],G8inc=g['comp'],G8post=g['test'],R8=t['held'],R8post=r8['post'],R8max=t['upper']))
 assert len(a)==21
 write('budget',a);write('summary',z)
 for k in ['ms','perTile','perPixel']:
  t=[float(x[k])for x in a if x[k]!=''];print(k,min(t),np.median(t),max(t))
 print('counts',{k:sum(int(t[k])for t in get('integer'))for k in ['one','two','pixels','blank','touched']})
 print('G8 max',max(int(t['max'])for t in get('integer')))
 print('R8',{k:sum(int(t[k])for t in get('flip')if t['view']=='err')for k in ['live','flippable','blocks','locked']})
 for k in ['G8','G8inc','G8post','R8','R8post']:
  v=[float(t[k])for t in z];print(k,sum(x>0 for x in v),min(v),np.median(v),max(v))
 print('G8 regression')
 print([(t['case'],round(float(t['G8']),5),round(float(t['R8']),5))for t in z if t['split']=='eval'])
 f=np.load(data/'g8.npz')
 for v in read(data/'frozen.csv'):
  assert np.array_equal(np.rint(f[v['k']][int(v['center'])]*4096),[int(v['x'+str(k)])for k in range(14)])
 print('all gates and coefficients checked')
if __name__=='__main__':
 write('verification',[dict(action='rectangle',count=mask_test()),dict(action='price interval',count=limit_test()),dict(action='angular exhaust in plane.py',count=221)])
 check()
