from axes import loadP
from joint import *
import joint
def bank(i):
 v,f,info=inputs(i);q=loadP(i)
 n=len(v['m']);jj=np.arange(n);r=v['edge']==2;idx=np.where(r)[0]
 tu=r.cumsum()-1; assert tu.min()==0
 R=v['pr'].astype('i4')
 sub=(v['m']>0)
 A=info[1][1]
 second=np.zeros(n,'i4');second[sub]=A
 state=v['state'].astype('i4')
 m=v['m'].astype('i4');l=v['span'].astype(int);p=v['position'].astype(int)
 mode=v['mode'];mass=v['mass'].astype('i4');oc=v['occupied']
 def past(x):
  s=np.r_[0,np.cumsum(x)];return s[jj]-s[idx[tu]]
 def before(x,lag=1):
  return np.where(jj>=idx[tu]+lag,x[jj-lag],0)
 den=jj-idx[tu];z1=past(m>0);z2=past(m>1);z3=past(m.clip(0,4));s0=past(np.where(r,0,(512*(m>0)-R)))
 s1=past(np.where(sub,512*(m>1)-second,0))
 o0=((z1*8)//np.maximum(den,1)).clip(0,7)
 # Extra features computed only from transmitted prefixes. Slice QP stored in node.
 f.update(S=np.searchsorted([22,26,30,34,38,42],q['node'][:,0]-64)[tu],
  Z=m[idx[tu]].clip(max=4)*(1-r.astype(int)),Y=np.minimum(4,before(m)),
  T=np.where(r,0,np.minimum(4,(l-p)*4//l)+1),
  U=np.minimum(6,z1),J=np.minimum(4,z2),X=np.minimum(4,z3*2//np.maximum(1,den)),
  F=np.minimum(4,z2*4//np.maximum(1,z1)),D=np.minimum(4,z1*4//np.maximum(1,l-p)),K=np.minimum(5,(np.maximum(0,l-p-z1)*4//l)),
  M=(mass>0).astype(int)+2*(mass>oc),N0=o0,H=np.searchsorted([-512,-128,128,512],s0),I0=np.searchsorted([-512,-128,128,512],s1),
  W=(before(m)>0)*1+2*(before(m,2)>0)+4*(before(m,3)>0),
  L0=np.searchsorted([1,2,4,8,16,32,64,128],l),V0=np.where(r,0,1+np.searchsorted([63,127,255,383,447],R)),
  B0=np.searchsorted([3,5,7,9,11,13],q['maxX'][tu]+q['maxY'][tu]),R0=np.minimum(3,((l-p+1)*4)//l),
  P0=np.minimum(3,q['prediction'][tu]//3),
  Q=np.minimum(4,(state%2)+2*(v["edge"]>0)),
  K0=np.searchsorted([0,1,3],l-p),O0=np.minimum(5,z3),
  A0=np.minimum(6,(q['maxX'][tu]+q['maxY'][tu])//4),G0=np.minimum(5,(l*8)//(2**((q['maxX'][tu]+q['maxY'][tu]+2)//2)).clip(1)))
 f['I0']=np.searchsorted([-512,-128,128,512],s1)
 # Last-coordinate normalized descriptors, valid for the entire current TU.
 f.update(Lx=np.searchsorted([1,2,4,8],v['x'][idx][tu]),Ly=np.searchsorted([1,2,4,8],v['y'][idx][tu]))
 for k,(ok,s,y)in enumerate(info):
  assert all(not (v0<0).any()for v0 in f.values())
  a={key:v0[ok].astype('u1')for key,v0 in f.items() if key in newdims}
  np.savez(cache/f'a{i}_{k}.npz',**a)
newdims=dict(S=7,Z=5,Y=5,T=6,U=7,J=5,X=5,F=5,D=5,K=6,M=4,N0=8,H=5,I0=5,W=8,L0=9,V0=7,B0=7,R0=4,P0=4,Q=5,K0=4,O0=6,A0=7,G0=6,Lx=5,Ly=5)
def columns(i,b):
 with np.load(cache/f'k{i}_{b}.npz')as p:base={k:p[k]for k in p.files}
 with np.load(cache/f'a{i}_{b}.npz')as a:
  base['target']=base.pop('Y');base['inp']=base.pop('R')
  base.update({k:a[k]for k in a.files})
 return base
def initset(ix,b):
 t=[columns(i,b)for i in ix];d={k:np.concatenate([v[k]for v in t])for k in t[0]}
 return d,np.cumsum([len(v['target'])for v in t])
dims.update(newdims)
def field(d,key):
 t=np.zeros(len(d['target']),'i4');n=1
 for k in key.split('_'):
  t=t*dims[k]+d[k];n*=dims[k]
 assert t.max()<n and t.min()>=0,key
 return t,n
def fit(d,keys,eps=8,epochs=3):
 R=d['inp'].astype(float);Y=d['target'].astype(float)
 z=np.log((R+.5)/(511.5-R));w={};ix={}
 for k in keys:
  a,n=field(d,k);ix[k]=a;w[k]=np.zeros(n)
 for _ in range(epochs):
  for k in keys:
   idx=ix[k];a=w[k];n=len(a);p=1/(1+np.exp(-z));g=np.bincount(idx,Y-p,minlength=n);h=np.bincount(idx,p*(1-p),minlength=n)
   dx=np.clip(.85*(g-eps*a)/(h+eps),-1.5,1.5);w[k]+=dx;z+=dx[idx]
 return w
def evaluate(d,w):
 R=d['inp'].astype(int);y=d['target'].astype(int);z=np.log((R+.5)/(511.5-R))
 for k,a in w.items():z+=a[field(d,k)[0]]
 new=np.floor(512/(1+np.exp(-z))).astype(int).clip(0,511)
 return (lut[R,y]-lut[new,y])/32768.
def methods(b):
 s='C_i C_V d_s f_a m_o c_s e_s e_l o_s N_s M_V f_m g_i z_c d_g T_d p_I0 I0_s H_v u_s d_S k_w y_i' if not b else 'A_i A_V r_s f_s o_s e_s e_l o_r r_i N_a r_V0 e_V p_I0 H_V I0_V V0_s d_g Lx_Ly k_h f_Z Q_s f_R0'
 f='i_f h_S P_s P_f l_c l_N s_J s_L s_T s_o s_Y s_z S_s e_N a_Z a_N0 a_F a_B a_H a_I0 S_g p_s A0_i W_a W_t R0_i Lx_Ly n_N d_q z_g f_H x_y X_F U_S B0_l T_G0 K_D K_J'
 return list(dict.fromkeys((s+' '+f).split()))
def go(b):
 tr=ids('learn');dv=ids('select');a,nt=initset(tr,b);b0,nd=initset(dv,b);res=[]
 for name,keys,reg in [('short',methods(b)[:20],6),('full',methods(b),12)]:
  w=fit(a,keys,reg,4)
  for ix,h,n in [(tr,a,nt),(dv,b0,nd)]:
   r=evaluate(h,w);values=[g.sum()*100/int(source()[i]['bits'])for g,i in zip(np.split(r,n[:-1]),ix)]
   print(b,name,ix[0],sum(len(v)for v in w.values()),round(np.mean(values),5),np.round(values,3),flush=True)
   for i,x in zip(ix,values):res.append(dict(i=i,head=b,model=name,g=x))
 return res
if __name__=='__main__':
 import sys
 if 'generate'in sys.argv:
  with ProcessPoolExecutor(3)as ex:list(ex.map(bank,range(40)))
 with ProcessPoolExecutor(2)as ex:write('marks',sum(ex.map(go,[0,1]),[]))
