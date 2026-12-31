from init import *
from concurrent.futures import ProcessPoolExecutor
lut=np.load(data/'lut.npy')
def shapes(d):
 m=d['m'].astype('i4'); I=d['inter'].astype('i4')+2*(d['mode']==2)+4*(d['mode']==3)
 p=d['position'].astype('i4');L=d['span'].astype('i4');edge=d['edge'].astype('i4')
 h=d['maxX'].astype('i4')+d['maxY'];diag=d['x'].astype('i4')+d['y']-2
 # Three families of significance contexts. Index is available before significance is read.
 c=d['ctx'].astype('i4')
 tag=(c>=445)*1+(c>=837);u=d['state'].astype('i4');a=u%2
 M=d['mass'].astype('i4');O=d['occupied'].astype('i4');R=M-O;step=d['step'].astype('i4')
 z=d['nz'].astype('i4')-1
 ahead=np.where(d['group']==2,(L-1)%16,15)+1-step
 f={};f['i']=I;f['v']=np.where(a==0,0,1+u//2);f['s']=u;f['a']=a;f['b']=u//2
 f['m']=M.clip(0,12);f['o']=O;f['r']=R.clip(0,8);f['c']=np.minimum(5,(M+1)//2)
 f['g']=tag;f['e']=edge;f['t']=np.searchsorted([0,2,9],diag);f['d']=np.searchsorted([1,4],diag)
 f['f']=np.searchsorted([0,1,2,4,9,15],diag)
 f['h']=np.searchsorted([6,10,14,18],h);f['l']=np.searchsorted([1,2,4,8,16,32,64,128],L)
 f['q']=np.searchsorted([0,1,2,3,7,15],L-p);f['p']=np.searchsorted([1,2,4,8,16,32,64],p)
 f['z']=np.minimum(4,z);f['j']=np.minimum(3,ahead);f['n']=np.clip((z*4)//(ahead+1),0,3)
 f['x']=np.searchsorted([1,2,4,8,16],d['x']);f['y']=np.searchsorted([1,2,4,8,16],d['y'])
 f['w']=np.searchsorted([0,2,5,12],abs(d['x'].astype('i4')-d['y']))
 f['u']=np.clip(z*2-ahead,-3,3)+3
 f['k']=np.searchsorted([1,4,8],step);f['A']=np.minimum(6,R)+7*f['t']+1
 f['A'][edge==2]=0
 f['C']=f['v']*18+f['c']+np.where(diag<2,12,np.where(diag<5,6,0))
 f['B']=np.where(p==1,0,np.where(d['x']==1,1,np.where(d['y']==1,2,3)))
 f['L']=np.where(L==p,0,np.where(L==p+1,1,2))
 f['N']=np.where((L==p)|(ahead==0),0,np.where(z==0,1,2+(4*z//(ahead+1)).clip(0,3)))
 return f
dims=dict(i=6,v=3,s=4,a=2,b=2,m=13,o=6,r=9,c=6,g=3,e=3,t=4,d=3,f=7,h=5,l=9,q=7,p=8,z=5,j=4,n=4,x=6,y=6,w=5,u=7,k=4,A=29,C=54,B=4,L=3,N=6,P=16,V=8,G=2)
def addr(f,n):
 t=f[n[0]].astype('i4')
 for k in n[1:]:t=t*dims[k]+f[k]
 return t
def inputs(i):
 v=loadL(i);y=v['m'];q=shapes(v);r=v['pr'];p=v['edge']==0
 mask=y>0;g1=v['g1'][mask];u=np.where(y[mask]>1,511-np.searchsorted(lut[:,0],g1),np.searchsorted(lut[:,0],g1))
 assert np.array_equal(g1,lut[u,(y[mask]>1).astype('i4')])
 assert np.array_equal(v['sig'][p],lut[r[p],(y[p]>0).astype('i4')])
 return v,q,[(p,r[p],(y[p]>0).astype('f8')),(mask,u,(y[mask]>1).astype('f8'))]
cache=root/'cache';cache.mkdir(exist_ok=True)
def features(i):
 v,f,info=inputs(i)
 for b,(ok,r,y)in enumerate(info):
  q={k:f[k][ok].astype('u1')for k in f}
  q['P']=np.searchsorted([7,15,31,63,95,127,191,255,319,383,415,447,479,495,503],r).astype('u1')
  q['V']=q['P']//2;q['G']=(q['P']>7).astype('u1')
  np.savez(cache/f'k{i}_{b}.npz',**q,Y=y.astype('u1'),R=r.astype('i2'),fr=v['fr'][ok])
def table(idx,b,keys):
 ar=[]
 for i in idx:
  with np.load(cache/f'k{i}_{b}.npz')as g:
   ar.append({k:g[k]for k in sorted(set(''.join(keys))|{'R','Y','fr'})})
 z={k:np.concatenate([q[k]for q in ar])for k in ar[0]}
 x=[addr(z,k)for k in keys]
 y=z['Y'].astype(float);r=z['R'].astype(int)
 return x,y,r,[len(q['Y'])for q in ar],z['fr']
def estimate(keys,X,Y,R,raw=True,l2=8,cycles=5):
 n=[int(np.prod([dims[c]for c in k]))for k in keys]
 w=[np.zeros(m)for m in n];z=np.log((R+.5)/(511.5-R))if raw else np.full(len(Y),0.)
 # Iteratively reweighted coordinate updates. Penalize rare labels.
 for epoch in range(cycles):
  for a,idx in enumerate(X):
   p=1/(1+np.exp(-z));N=np.bincount(idx,p*(1-p),minlength=n[a])
   g=np.bincount(idx,Y-p,minlength=n[a])
   step=np.clip(.88*(g-w[a]*l2)/(N+l2),-2.,2.)
   z+=step[idx];w[a]+=step
 return w,z
def metric(z,R,Y):
 base=lut[R,Y.astype(int)]/32768
 q=np.floor(512/(1+np.exp(-z))).astype('i4').clip(0,511)
 return base-lut[q,Y.astype(int)]/32768
def run(b):
 ix=ids('learn');sl=ids('select')
 sets=[['C','i','f','m','o','s','N','l','L','h','B','g','z','k','q'],['A','i','f','r','o','s','N','e','l','g','z','q','h','B','L']]
 more=[['iC','sd','sc','so','Bg','is','id','io','fg','dc','qg','Ng','Ns','Nd','NL','uC','lr','zh','hl','kl','il','ip','xp','yp','pL'],['iA','ir','is','se','es','oA','pA','gs','ef','gA','sr','so','Nos','iq','gN','Ni','lA','ep','xB','yB','il','or','lh','Bk','fN']]
 r=[]
 for tag,extra,raw in [('static',[],False),('ctx',[],True),('static2',more[b],False),('ctx2',more[b]+['P','VC'if b==0 else 'VA','iV','sV','eV','gV'],True)]:
  ks=sets[b]+extra;X,Y,R,n,fr=table(ix,b,ks);w,z=estimate(ks,X,Y,R,raw,l2=6,cycles=5)
  for ii in [ix,sl]:
   if ii==sl:
    X,Y,R,n,fr=table(ii,b,ks);z=np.log((R+.5)/(511.5-R))if raw else np.full(len(Y),0.)
    for a,k in zip(w,X):z+=a[k]
   delta=metric(z,R,Y);v=[]
   for i,m in zip(ii,np.split(delta,np.cumsum(n)[:-1])):
    v.append(m.sum()*100/int(source()[i]['bits']))
    r.append(dict(i=i,head=b,method=tag,gain=v[-1]))
   print(b,tag,ii[0],round(float(np.mean(v)),4),np.round(v,3),flush=True)
 return r
if __name__=='__main__':
 import sys
 if 'generate'in sys.argv:
  with ProcessPoolExecutor(4)as f:list(f.map(features,range(40)))
 with ProcessPoolExecutor(2)as f:write('factor',sum(f.map(run,[0,1]),[]))
