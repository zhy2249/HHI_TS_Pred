from identified21 import *
def report21(tag='law',part='select',write=True):
 a=tab21(tag+'_plans');tr=load(part)
 f=np.fromfile(work21/(tag+'.ctrl'),'<i2').reshape(len(a),-1)
 src={(x['i'],x['idx']):x for x in tab21(tag+'_raw')}
 ref={x['i']:x for x in tab21('mom_'+part)}
 out=[];per=[]
 for ix,v in by(tab21('probe_'+tag+'_'+part),lambda x:int(x['idx'])).items():
  assert len(v)==len(ref) and all(u['original']==ref[u['i']]['digest']and u['hash']==src[u['i'],str(ix)]['hash']for u in v)
  key=a[ix];z=f[ix];b=z[16:].reshape(48,16,16).astype(float)
  k=z[0];y=b.copy();y[:,:,15]=-1.;y[:,:,0]=(b[:,:,0]+b[:,:,1])/8.;y[:,:,1]=0;y[:,:,k]=b[:,:,1]/8.
  y=y.reshape(48,-1)
  lin=(tr[2]*y).sum()*tr[4]
  init=project_score(tr,y).sum()
  assert abs(init-float(key['dev']))<1.e-8
  sums=lambda v,k:sum(float(i[k])for i in v)*tr[4]*math.log(2)
  d={k:sums(v,k)for k in ('linear','energy','delta','score','kl')}
  assert abs(d['linear']-lin)<1.e-8,(key,lin,d['linear'])
  q=dict(tag=key['tag'],idx=ix,approx=init,block=lin-init,tangent=d['linear']-d['energy'],ratio=d['energy']/(lin-init),**d)
  out.append(q);print(ix,*[round(q[k],6)for k in ['approx','block','linear','energy','tangent','score','kl','delta']])
 if write:save21('gap_'+tag,out)
 else:assert tab21('gap_'+tag)==[{u:str(a)for u,a in q.items()}for q in out]
if __name__=='__main__':report21(*sys.argv[1:])
