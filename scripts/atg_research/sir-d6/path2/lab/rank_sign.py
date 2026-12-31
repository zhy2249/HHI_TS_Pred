from common import *
import numpy as np
dt=np.dtype([('u','<u2'),('r','<u2'),('ctx','<u2'),('nz','<u2')]+[(z,'u1')for z in 'ynjqgtwcphkl']+[(z,'<u4')for z in ['C','D','lo','best','norm','peak','deq','units']])
assert dt.itemsize==52
def samples(id):
 v=np.fromfile(wk/'sign'/('%03d'%int(id))/'path.dat',dt)
 assert (v['ctx']>=1299).all()and(v['ctx']<1307).all()and(v['C']<=v['D']).all()and(v['y']<=1).all()
 return v
def fields(v):
 I=lambda n:v[n].astype('i8')
 c=I('ctx')-1299;edge=I('units');margin=I('D')-I('C');radius=I('C')+I('D');amp=I('norm')
 def log(v):return np.floor(np.log2(1.+v)).astype('i8')
 size=log(amp);a=(I('j')*4+I('n')-1);tier=I('p')-64
 ratio=(16*margin)//(1+radius);scaled=np.minimum((8*margin)//(1+2*amp),8);dist=log(margin)
 # Ordinal, dimensionless and scale-conditioned forms.
 q=np.minimum(31,(32*margin)//(1+radius))
 sat=np.minimum(31,(16*margin)//(amp+1));compact=log((1024*margin)//(radius+1))
 depth=np.minimum(31,log(4*edge+radius)-log(edge)+8)
 rel=log((256*margin)//(edge+1))
 zero=(I('k')+I('l')==0).astype(int)
 sign=(I('best')>>(I('n')-1-I('j')))&1
 return dict(flat=0*c,ctx=c,physical=I('c')*2+(I('w')==1),causal_n=a+16*c,visible=I('w').clip(0,8)+9*(a+16*c),norm_log=size,amp_gate=c*32+size,alt=dist,unit=rel,margin=ratio,contrast=q,compact=compact,template=sat,scaled=scaled,raw_ctx=c*32+dist,amp_ctx=c*32+scaled,
   contrast_ctx=c*32+q,contrast_time=(a*8+c)*32+q,dual=q*9+scaled,dual_ctx=(c*32+q)*9+scaled,step_ctx=(c*32+q)*2+zero,polarity=(c*32+q)*2+sign,depth=(c*32+q)*32+depth,size_ctx=(c*32+q)*32+size,noise=(c*32+q)*32+rel,energy=(q*32+rel)*9+scaled,temp=(c*32+q)*16+np.clip(tier//4,0,15),step=(c*32+q)*32+np.minimum(31,log(I('nz'))*4+I('j')),tier=(c*32+q)*4+I('j'))
def base(v):
 return np.where(v['y'],(v['r']+.5)/512.,(511.5-v['r'])/512.)
def run():
 old=take('keycheck_train');new=take('keycheck_select');h={}
 for r in old:
  v=samples(r['i']);assert len(v)==int(r['n'])
  for k,x in fields(v).items():
   assert x.max()<65536
   if k not in h:h[k]=np.zeros((65536,2))
   for y in (0,1):h[k][:,y]+=np.bincount(x[v['y']==y],minlength=65536)
 out=[]
 for r in new:
  i=r['i'];data=co[i];v=samples(i);y=v['y'].astype('i8');p0=base(v);total=100/int(data['bits'])
  assert abs(-np.log2(p0).sum()-float(r['host']))<1e-3
  for k,x in fields(v).items():
   t=h[k];mask=(t.sum(1)>0);pred=(t[:,1]+4)/(8+t.sum(1));p=(np.clip((512*pred).astype('i8'),0,511)+.5)/512
   amount=np.log2(np.where(y,p[x],1-p[x])/p0)
   out.append(dict(i=i,seq=data['seq'],cfg=data['cfg'],qp=data['qp'],id=k,n=len(x),size=int(mask.sum()),missing=int((~mask[x]).sum()),delta=total*amount.sum(),base=total*float(r['host']),overhalf=total*amount[(v['j']>0)].sum()))
 export('sign_costs',out);tab=report(out,['delta','base','overhalf','size'],['id']);export('sign_summary',tab)
 for key,sub in sorted(by(tab,lambda v:v['id']).items(),key=lambda t:-mean(x['delta']for x in t[1])):
  print(key,int(sub[0]['size']),*[round(r['delta'],5) for r in sub])
 # Outcome by normalized cost gap on the 19 sources
 a=h['contrast'];export('rank_scale',[dict(key=i,count=int(x.sum()),ones=int(x[1]),p=x[1]/x.sum())for i,x in enumerate(a[:32]) if x.sum()])
if __name__=='__main__':run()
