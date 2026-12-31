from tune27 import *
def adjust(mode,penalty,action,only):
 H,G=objective(mode,penalty)
 if action=='box':
  # preserve the original per-slot trust region before aggregating parameters.
  z=continuous(H,G,old()[1],1.)-to_matrix(expand(old()[1]))
  G=2*(H@z[:,:,None])[:,:,0]
 if action=='diag':
  scale=H.diagonal(axis1=1,axis2=2)
  G=G/np.maximum(1.,abs(G/scale)*.5/np.repeat([.75,4.,12.,4.,12.],16))
 if only:G[:,:16]=0
 return H,G
def run(save=True):
 base=np.load(work27/'joint.npz');x=old()[1];a=read()[0];f=adjoint()[0][0]
 rec=[dict(model=0,method='original',K=16,bytes=10112,desc='0')];values=[x];codes={};records=[]
 for id in (4,6):
  bank,label,S,r=[base[f'{id}_{j}'].astype(int)for j in range(4)]
  K=len(bank)
  for action,alpha,m,pen,only in [('box',.7,0,.16,0),('box',1.,0,.16,0),('box',1.,1,.16,0),('diag',1.,0,.16,0),('diag',1.,1,.16,0),('gradient',.12,0,.16,0),('gradient',.2,0,.16,0),('gradient',.2,1,.16,0),('gradient',.3,0,.16,1),('diag',1.,0,.16,1)]:
   H,G=adjust(m,pen,action,only)
   for bits in ((4,3)if action in ('box','diag') and not only and m==0 else (4,)):
    obj,T,W,L=run_bank(H,G,label,S,bank,alpha,bits,3)
    i=len(rec);values.append(obj)
    z=delta(obj,x)
    b=3072+384*(K-1).bit_length()//8+K*64+bits*768+(K*4 if bits==3 else 0)
    info=dict(model=i,method=f'{action}{bits}',K=K,bytes=b,desc=f'{m}_{alpha}_{only}')
    rec.append(info);records.append(dict(**info,price=total(a,z).sum(),dot=(f*z).sum(),peak=abs(z[:,:16]).max(),read=abs(z[:,:16]).mean()))
    for k,v in enumerate([T,label,S,W,L]):codes[str(i)+'_'+str(k)]=v.astype('<i2')
    if save:print(i,bits,K,action,round(total(a,z).sum(),5),round((f*z).sum(),5),flush=True)
 if save:
  with (work27/'trust.npz').open('wb')as f:np.savez(f,**codes);f.flush();os.fsync(f.fileno())
  output('trust',rec,values);save27('estimate',records)
 return rec,values,codes
if __name__=='__main__':run()
