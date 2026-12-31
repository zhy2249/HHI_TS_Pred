from pilot import *
from concurrent.futures import ProcessPoolExecutor
def compute(a,lab,weights,ids):
 # Angle tied, target only, carrier only
 out=[]
 for kk in ('both','carrier','target'):
  q=a[:,:,:,0] if kk!='target'else a[:,0:1,:,0]
  d=a[:,:,:,1] if kk!='carrier'else a[:,0:1,:,1]
  j=q+d;E=j[:,0].min(1)
  for mi,h in enumerate(masks):
   x,y=cut(j,h)
   for alt,(v,w) in enumerate(((x,y),(y,x))):
    # alt=0 rotate h=0 branch. Others keep the old map
    new=np.minimum(v,w[:,:1]);diff=E[:,None]-new
    low=v[:,0]>w[:,0];pick=v<w[:,:1]
    f=(1-np.maximum(0,np.maximum(v,w[:,:1])-E[:,None])).clip(0)
    dbase=np.minimum(v,w[:,:1])-np.minimum(v[:,:1],w[:,:1])
    gain=(diff*weights[:,None]).sum(0)
    free=((f-f[:,:1])*weights[:,None]).sum(0)
    reopt=((diff*np.where(low[:,None],pick,~pick))*weights[:,None]).sum(0)
    for idx,tick in enumerate(ticks):
     out.append([kk,mi,alt,int(tick),gain[idx],free[idx],reopt[idx]])
 return out
def solve(args):
 i,mode=args;p,h=get(i,mode);a=np.load(cache/f'mat{mode}{i}.npy')
 out=[]
 for intra in [0,1]:
  ix=h[:,4]==intra
  w=np.full(int(ix.sum()),100/int(points()[i-6]['whole_bits']))
  for typ,m,z,t,g,f,o in compute(a[ix],None,w,i):
   out.append(dict(i=i,mode=mode,intra=intra,type=typ,lab=m,rotate=z,tick=t,gain=g,F=f,switched=o))
 return out
def order(Z):
 for mode in ['fixed','occupied']:
  for intra in [0,1]:
   ys=[z for z in Z if z['intra']==intra and z['mode']==mode]
   for key in ['gain','F']:
    ys0=[z for z in ys if z['i']==6]
    ix=lambda k:{i:np.array([z[k]for z in ys if z['i']==i])for i in ids('learn','select')}
    val=ix(key);g=ix('gain')
    sel=lambda t,p:np.mean([t[i]for i in ids(p)],0)
    wins=np.argsort(-sel(val,'learn'));ind=wins[0];q=ys0[ind]
    print(mode,intra,key,q['type'],q['lab'],q['rotate'],q['tick'],np.round([sel(val,'learn')[ind],sel(g,'learn')[ind],sel(g,'select')[ind]],6))
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:z=sum(ex.map(solve,it.product(ids('learn','select'),['fixed','occupied'])),[])
 save('branches',z);order(z)
