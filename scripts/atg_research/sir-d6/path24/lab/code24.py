from solve24 import *
def quant(a,h,p=8,shared=False):
 if p==8:return (2*np.rint(a/2)).clip(-256,254).astype(int)
 m=2**(p-1)
 levels=np.array([4,8,16,32,64,128])
 t=np.rint(a[:,None,:]/levels[None,:,None]).clip(-m,m-1)*levels[None,:,None]
 z=t-a[:,None,:];w=np.einsum('tki,tij,tkj->tk',z,h,z)
 return t[np.arange(len(t)),w.argmin(1)].astype(int)
def construct(save=True):
 t=loadp('train');v=loadp('select')
 cards=[];samples=[];lin=run(False)[0]
 for k,fields,categories in [(0,'012',[8,4]),(1,'01',[8,4]),(1,'012',[8]),(2,'01',[8])]:
  for prec in categories:
   for a in (0.,.25,.7,1.):
    w=solve(t,k,list(map(int,fields)),a)
    z=np.zeros_like(w)
    for r in map(int,fields):
     u=slice(r*16,r*16+16)
     z[:,u]=quant(w[:,u],t[0][:,u,u],prec)
    b=metric(v,k,z)
    body=z[:,:48].reshape(48,3,16)
    entries=dict(id=len(cards),kind=k,fields=fields,prec=prec,alpha=a,proxy=sum(b[2]),i0=round(np.percentile(abs(body[:,0]),90),5),i1=round(np.percentile(abs(body[:,1]),90),5))
    samples.append(body);cards.append(entries)
 if save:
  save24('plane_cards',cards)
  with (work24/'flat.int').open('wb')as f:f.write(np.asarray(samples,'<i2').tobytes());f.flush();os.fsync(f.fileno())
 return cards,samples
if __name__=='__main__':construct()
