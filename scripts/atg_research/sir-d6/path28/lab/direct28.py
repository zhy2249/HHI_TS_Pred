from evolve28 import *
def read28(part):
 v=np.fromfile(work28/(part+'.state'),'<f8').reshape(8,384,1094)
 H=v[:,:,:1024].reshape(8,384,32,32)
 H=H+np.swapaxes(np.tril(H,-1),2,3)
 x=tab28(part+'_mom');ref={q['i']:q for q in tab28('latent_'+part)}
 assert len(ref)==len(x)and all(ref[z['i']]['digest']==z['digest']and ref[z['i']]['n']==z['n']for z in x)
 assert all(v[:,:,1088].sum(1)==sum(int(z['samples'])for z in x))
 ratio=np.array([sum(float(z[f'm{j}'])for z in x)/sum(float(z['total'])for z in x)for j in range(8)])
 return H,v[:,:,1024:1056],v[:,:,1056:1088],v[:,:,1088:],ratio
def train28(d,p,ix,alpha=0.,reg=.002,guard=4.,bits=16):
 H,b,g,_,_=d
 x=H[p][:,ix[:,None],ix]
 z=x.diagonal(axis1=1,axis2=2)
 x+=np.eye(len(ix))[None,:,:]*(guard+reg*z[:,None,:])
 r=np.linalg.solve(x,(b[p][:,ix]+alpha*g[p][:,ix])[:,:,None])[:,:,0]
 w=np.zeros((384,32));w[:,ix]=r
 return np.rint(w*64/math.log(2)).clip(-2**(bits-1)+1,2**(bits-1)-1).astype('<i2')
def calc28(d,p,code):
 H,b,g,t,_=d
 W=code.astype(float)*math.log(2)/64
 e=t[p,:,4]+(W*((H[p]@W[:,:,None])[:,:,0]-2*b[p])).sum(1)
 r=t[p,:,5]-(g[p]*W).sum(1)
 return e.sum()/t[p,:,4].sum(),(.5*e+r).sum()/math.log(2)
def generate(save=True):
 tr=read28('train');dv=read28('select')
 rows=[];codes=[]
 for p in range(8):
  for l in ([0]if p==0 else [16]):
   for aux in [0,4,8,12,16]:
    if not l+aux:continue
    ix=np.r_[:l,16:16+aux]
    for alpha in ([0.,.25,1.]if aux in (8,16)else[0.]):
     code=train28(tr,p,ix,alpha)
     stat=calc28(tr,p,code);v=calc28(dv,p,code)
     rows.append(dict(id=len(rows),p=p,active=l,aux=aux,alpha=alpha,peak=int(abs(code).max()),train=stat[0],dev=v[0],devLoss=v[1],trainState=tr[4][p],devState=dv[4][p]))
     codes.append(code)
 pool=np.stack(codes)
 if save:
  save28('projection',rows)
  with (work28/'heads.i16').open('wb')as f:f.write(pool.tobytes());f.flush();os.fsync(f.fileno())
  for z in rows:
   if z['aux']in (8,16)and z['alpha']==0.:print(z['id'],z['p'],z['aux'],*[round(z[k],4)for k in ('devState','dev','peak')])
 return rows,pool
if __name__=='__main__':generate()
