from risk import *
def choose(typ,mode='narrow'):
 # Physical factors: support scale, boundary, coarse activity, source motion class, current adaptive priors.
 shared='qp PT PA slice co uv sx sy aspect area QT shape rel near B fill'.split()
 if typ=='A':spec='Q v t x stage other alive remain u s l vol h k C w B x g front'.split()
 elif typ=='S':spec='state step nz f local o g s C G0 L0 tilt weight outerX outerY relX relY relative over span y0 x0 xy S W N Z low Y D p'.split()
 elif typ=='M':spec='state step nz f local o g s C G0 L0 tilt weight first outerX outerY relX relY relative over span y0 x0 xy S W N Z low Y D p sigP H'.split()
 else:spec='state step nz local occup first relX relY relative span over y0 x0 xy weight tilt addr g1 sigP stage energy previous'.split()
 ans=set(shared+spec+['prior','fast','slow','polar','gap'])
 if mode in ('local','cheap','site','flat'):ans-=set('rel shape near B fill front'.split())
 if mode in ('narrow','cheap'):ans-=set('N H gap S D W D G0 relative area'.split())
 if mode=='wide':return None
 return ans
def tree(typ,subset,nt,depth,rate,limit,reg):
 bank0=[];use=choose(typ,subset)
 for i in ids('learn'):
  with np.load(cache/f'bank{typ}{i}.npz')as a:
   x=a['X'];y=a['Y'];r=a['R'];names=a['names'].tolist()
   idx=[j for j,k in enumerate(names)if use is None or k in use]
   rng=np.random.default_rng(401+i);ind=rng.choice(len(y),min(limit,len(y)),replace=False)
   bank0.append((x[np.ix_(idx,ind)],y[ind],r[ind]))
 X,Y,R=[np.ascontiguousarray(np.concatenate(k,axis=-1))for k in zip(*bank0)]
 rules=np.empty((nt,depth,2),'i4');steps=np.empty((nt,2**depth),'i4')
 lib.generate(len(Y),len(X),64,nt,depth,rate,reg,*[k.ctypes.data for k in [X,Y,R,rules,steps]])
 names=[names[k]for k in idx]
 return rules,steps,names
def save_model(name,t,model):
 u,v,n=model;np.savez(cache/f'model_{name}_{t}.npz',rules=u,steps=v,names=n)
def go(t):
 kind,mode=t
 reg={'narrow':5,'cheap':5,'wide':7}[mode]
 spec={'narrow':(16,7,.50,45000),'cheap':(12,7,.55,45000),'wide':(36,6,.36,45000)}[mode]
 md=tree(kind,mode,*spec,reg)
 name='p'+mode;save_model(name,kind,md)
 rec=[]
 for i in ids('learn','select'):
  f,y,r=bank(i,kind);B=int(source()[i]['bits'])
  for j,z in enumerate(scores(f,md),1):
   if j not in [2,4,6,8,12,16,24,36]:continue
   v=100/B*(lut[r,y]-lut[predict(r,z),y]).sum()/32768
   rec.append(dict(i=i,kind=kind,model=name,N=j,gain=v))
 for mode1 in ('learn','select'):
  v=[a for a in rec if a['i']in ids(mode1)]
  print(name,kind,mode1,[round(float(np.mean([a['gain']for a in v if a['N']==j])),5)for j in sorted(set(a['N']for a in v))],flush=True)
 return rec
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:write('screen',sum(ex.map(go,it.product('ASMG',['narrow','cheap','wide'])),[]))
