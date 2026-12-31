from harmonics import *
def basis(b,form='grad',which='ep'):
 X=np.load(data/f"gradient{b['i']}.npz")['u'].T.astype(float)/16.
 m=b['n'];u=b['u'];sg=np.sign(b['o'])
 # signed carrier magnitude limited, centered on active normal residual or sign
 d=sg*(b['ep'] if which=='ep' else 1)
 kmax=len(b['L'])
 def sums(v):return np.bincount(u,v,minlength=kmax)[u]
 v=X
 cols=[]
 for j in range(4):
  a=v[:,j];t=sums(a*d)
  s2=sums((a*(d!=0))**2)
  sq=sums(a*a)
  if form=='solo':f=np.sign(t)*a
  elif form=='base':f=a
  elif form=='bounded':f=a*np.clip(t/(1+s2),-1,1)
  elif form=='norm':f=a*t/np.maximum(1,sq)
  elif form=='lags':f=a*np.sign(t)/np.sqrt(1+sq)
  cols.append(f)
 return np.stack(cols,axis=1)
def stats(i):
 b=batch(i)
 q=[]
 for selector in ['ep','all']:
  tables={f:basis(b,f,selector)for f in ['base','solo','bounded','norm','lags']}
  for nm,mask in [('zero',b['n']==0),('unit',b['n']==1),('large',b['n']>=2)]:
   for typ,c in [('all',np.ones(len(mask),bool)),('intra',b['I'][b['u']]>0),('inter',b['I'][b['u']]==0)]:
    ix=mask&c
    g=b['g'][ix];w=b['w'][ix];e=b['err'][ix];p=b['post'][ix]
    for form,y in tables.items():
     v=g[:,None]*y[ix];z=np.stack([w,e*w,p*w],1)
     a=(v*v).T@w;d=v.T@(e*w);k=v.T@(p*w)
     q.extend([dict(i=i,src=selector,key=nm,typ=typ,form=form,axis=j,M=a[j],B=d[j],F=k[j])for j in range(4)])
 return q
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:o=list(ex.map(stats,ids('learn','select')))
 write('carriers',sum(o,[]));r=[]
 for z in zip(*o):
  train=z[:12];dev=z[12:];h=z[0]
  x,g=[np.mean([[u[k]for k in ['M','B','F']]for u in v],0)for v in [train,dev]]
  a=x[1]/max(1e-10,x[0])
  r.append(dict(src=h['src'],key=h['key'],typ=h['typ'],form=h['form'],axis=h['axis'],r=a,learn=a*x[1],fit=a*(2*x[2]-a*x[0]),dev=a*(2*g[1]-a*g[0]),post=a*(2*g[2]-a*g[0])))
 write('modes',r)
 for tag in ['ep','all']:
  y=[t for t in r if t['src']==tag and t['key']=='zero']
  for t in sorted(y,key=lambda y:-y['learn'])[:8]:
   print(*list(t.values())[:5],np.round(list(t.values())[5:],6))
