from eight import *
import numpy as np
M=21
single=['quadratic','cubic','harmonic','student','paired','absolute','soft']
def spec():
 for j,k in enumerate(single):yield k,[14+j]
 for j,k in enumerate(single):yield 'axes_'+k,[j,j+7]
 yield 'all_2d',list(range(15,21))
 yield 'all_axes',[i for i in range(14)if i%7]
 yield 'full',[i for i in range(21)if i%7]
 yield 'pair_2d',[15,16]
 yield 'mix_l1',[5,12,19]
 yield 'cubic_mix',[1,8,15]
def solve(mode):
 a=np.fromfile(work8/f'mat{mode}.raw',np.dtype([('g','<f8',(M,)),('h','<f8',(M,M)),('n','i8')])).reshape(2,256)
 g=a['g'].sum(0);h=a['h'].sum(0);h=h+np.tril(h,-1).transpose(0,2,1)
 assert int(a['n'].sum())==11371089
 weights=[];train=[]
 for detail in [False,True]:
  for name,k in spec():
   z=g if detail else g.reshape(-1,8,M).sum(1)
   A=h if detail else h.reshape(-1,8,M,M).sum(1)
   b=np.linalg.solve(A[:,k][:,:,k]+32*np.eye(len(k)),z[:,k,None])[:,:,0]
   w=np.zeros_like(z);w[:,k]=np.clip(b,-4,4)
   fit=((z*w).sum()-.5*(w[:,:,None]*A*w[:,None,:]).sum())/np.log(2)
   w=w if detail else np.repeat(w,8,axis=0)
   train.append(dict(mode=mode,id=len(weights),variant=name,split=int(detail),fit=fit))
   weights.append(w)
 assert len(weights)==40
 with (work8/f'transfer{mode}.f').open('wb')as f:np.array(weights,np.float32).tofile(f);f.flush();os.fsync(f.fileno())
 return train
def calc():
 names={(a['mode'],a['id']):a for a in tab8('wave_model')}
 a=[]
 for mode in range(3):
  v=tab8(f'phase{mode}')
  for (i,j),q in by(v,lambda x:(x['i'],x['id'])).items():
   u=co[i];assert u['part']=='select'and len(q)==2
   key=names[str(mode),j];g=[100*float(z['bits'])/int(u['bits'])for z in q]
   a.append(dict(i=i,cfg=u['cfg'],seq=u['seq'],qp=u['qp'],mode=mode,variant=key['variant'],split=key['split'],gain=sum(g),inner=g[1],outer=g[0],changed=sum(int(z['changed'])for z in q)*100/sum(int(z['n'])for z in q)))
 save8('wave_pt',a)
 z=report(a,['gain','inner','outer','changed'],['mode','variant','split'])
 for r in z:
  b=[v['gain']for v in a if all(v[k]==r[k]for k in ['cfg','mode','variant','split'])]
  r.update(win=sum(x>0 for x in b),worst=min(b),best=max(b))
 save8('wave_eval',z)
 for mode in range(3):
  for v in ['quadratic','cubic','harmonic','absolute','all_2d','all_axes','full']:
   print(mode,v,*[(q['split'],q['cfg'],round(q['gain'],5))for q in z if q['mode']==mode and q['variant']==v])
if __name__=='__main__':
 if len(sys.argv)==1:save8('wave_model',sum([solve(k)for k in range(3)],[]))
 else:calc()
