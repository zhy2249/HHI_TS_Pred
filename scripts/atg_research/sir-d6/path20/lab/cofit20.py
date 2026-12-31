from merge20 import *
def fetch(g,m):
 if (work20/f'gram{g}.sum').exists():a=np.fromfile(work20/f'gram{g}.sum','<f8')
 else:a=np.load(work20/'grams.npz')['g'+str(g)]
 H=np.zeros((m,m));H[np.tril_indices(m)]=a[m:];H+=np.tril(H,-1).T
 return a[:m],H
def archive():
 src={r['i']:r for r in tab20('stats_train')if r['stream']=='0'}
 assert all(r['hash']==src[r['i']]['hash']for r in tab20('gradient'))
 vals={'g'+str(g):np.fromfile(work20/f'gram{g}.sum','<f8')for g in range(20) if K[g]}
 with (work20/'grams.npz').open('wb')as f:np.savez_compressed(f,**vals);f.flush();os.fsync(f.fileno())
 print('aggregate',sha(work20/'grams.npz'),flush=True)

def grid():
 masks={m['label']:unpack(int(m['index']))[0] for m in tab20('sparse')}
 masks['full']=np.array([(1<<int(k))-1 for k in K])
 opts=[]
 for a in ('full','none_12','bias_12','whole_12','bias_24','whole_24','bias_40','whole_40','bias_60','whole_60'):
  opts.append((a+'_A',masks[a],.0,.012,64))
  opts.append((a+'_B',masks[a],.38,.060,200))
  opts.append((a+'_C',masks[a],.75,.25,440))
 return opts

def closest(h,mean,t):
 step=int(t['step']);lo=int(t['zero']);delta=15*step
 options=np.arange(-2,3)[:,None]+lo
 options=options.reshape(-1,1)*np.ones((1,1),float)
 v=options+step*np.clip(np.rint((mean[None]-options)/step),0,15)
 val=((v-mean)**2*h).sum(1);return v[val.argmin()]
def refit(g,bank,mask,grad,ridge,eps):
 m=bank[-1][1].stop;gt,H=fetch(g,m)
 initial=np.concatenate([r[-1]for r in bank])
 h0=np.diagonal(H).copy()
 H.flat[::m+1]+=eps+ridge*h0
 h=np.diagonal(H)
 w=initial.copy()
 # Start at the optimal constant of each removed response with all others held fixed.
 for t,b,keys,index,x in bank:
  if not(mask>>int(t['j'])&1):
   w[b]=np.rint(h[b].dot(x)/h[b].sum())
 r=grad*gt-H@(w-initial)
 def obj():return float((w-initial).dot(.5*(r+grad*gt)))
 prior=obj()
 for it in range(10):
  for t,b,keys,index,x in (reversed(bank)if it%2==0 else bank):
   i=int(t['j'])
   dest=w[b]+r[b]/h[b]
   if not(mask>>i&1)or len(x)==1:
    v=np.full_like(dest,np.clip(np.rint(h[b].dot(dest)/h[b].sum()),-127,127))
   elif int(t['bits'])==8:v=np.clip(np.rint(dest),-127,127)
   else:v=closest(h[b],dest,t)
   d=v-w[b]
   if not d.any()or d.dot(.5*h[b]*d-r[b])>=-1.e-7:continue
   w[b]=v
   r-=d@H[b,:]
  z=obj()
  assert z>=prior-1e-5
  if z-prior<1:break
  prior=z
 out=[]
 for t,sl,keys,sub,x in bank:
  z=w[sl][sub].astype('i1')
  assert np.array_equal(z.astype(float),w[sl][sub])
  if not(mask>>int(t['j'])&1):assert np.all(z==z[0])
  out.append(z)
 return np.array(out),obj()
def train():
 _,B=coords();opts=grid()
 m=len(opts);res=np.zeros((m,354,64),'i1')
 q0=np.zeros(m)
 for g,b in enumerate(B):
  if not b:continue
  cache={}
  for j,(tag,mask,grad,ridge,eps)in enumerate(opts):
   key=(int(mask[g]),grad,ridge,eps)
   if key not in cache:cache[key]=refit(g,b,*key)
   a,q=cache[key];res[j,int(K[:g].sum()):int(K[:g+1].sum())]=a;q0[j]+=q
  print(g,len(cache),flush=True)
 out=[]
 for j,(tag,mask,grad,ridge,eps) in enumerate(opts):
  u=base_layout(mask)
  out.append(dict(label=tag,idx=j,signal=grad,reg=ridge,floor=eps,delta=q0[j],size=33106+u['fixed'],**u,digest=hashlib.sha256(res[j].tobytes()).hexdigest()))
 with (work20/'realloc.bin').open('wb') as f:f.write(res.tobytes());f.flush();os.fsync(f.fileno())
 save20('realloc',out)
if __name__=='__main__':
 if 'pack'in sys.argv:archive()
 train()
