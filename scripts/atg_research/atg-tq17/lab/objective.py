from front import *
# Compare channels with the exact same set of coefficient-vector costs. One slot per allowed (state, address).
def reward(z,b,cost,rule):
 f=z[:,:,12];k=z[:,:,6].astype('i4');t=z[:,:,9].astype('i4');s=z[:,:,10].astype('i4');h=z[:,:,11].astype('i4')
 n=np.where(t>3,t-2,t);on=f>=2
 if rule=='off':return np.zeros_like(f)
 if rule=='flat':return np.where(on& (k>=cost),2.,0.)
 if rule=='exit':return np.where(on & (k>=cost),shift(s^n,'full'),0.)
 y= ((h&1)<<1)+(h>>1) if not b else h^s
 if rule=='bare':y=h
 if rule=='one':return np.where(on&(k>=cost),shift(n^y,'one'),0.)
 if rule=='soft':return np.where(on&(k>=cost),shift(n^y,'soft'),0.)
 if rule=='blend':
  return np.where(on&(k>=cost),shift(n^y,'full'),np.where(on&(k>=7),shift(n^y,'one'),0.))
 return np.where(on & (k>=cost),shift(n^y,'full'),0.)
def alternative(z,i,mode):
 v=z[:,:,0]
 if mode=='charge':return v+z[:,:,3]
 if mode=='post':return v+z[:,:,2]
 if mode=='local':return v+z[:,:,1]
 if mode=='last':return v+z[:,:,4]
 if mode=='low':return v-.15*z[:,:,5]
 if mode=='high':return v+.15*z[:,:,5]
 return v
def diff(new,base,gain,oldgain,js,ib,ii):
 # new, base are aligned selections in their respective tables
 cost=base[:,0]-new[:,0];fee=gain-oldgain;j=cost+fee
 ret=np.column_stack([j,j+base[:,1]-new[:,1],j+base[:,2]-new[:,2],j+base[:,3]-new[:,3],j+base[:,4]-new[:,4],fee,-cost,base[:,5]-new[:,5]+fee, cost-base[:,5]+new[:,5],j.clip(min=0),(-j).clip(min=0),ib!=ii,base[:,9]!=new[:,9],(new[:,9]==base[:,9])&(ii!=ib),gain>0,new[:,13]==1])
 return ret
cols='raw local post alt last credit debit R D positive negative changed otherBasis sameIndex paid atom'.split()
def aligned(i,b):
 a,z=scenario(i,b);az,p=scenario(i,b,rp=True);assert np.array_equal(a,az)
 return a,z,p
def pair(z,p,b,k,mode):
 a=reward(z,b,k,mode);g=reward(p,b,k,mode)
 v=z[:,:,0];u=p[:,:,0];ar=np.arange(len(v))
 sel=[t.argmin(1)for t in [v,u,v-a,u-g]]
 no=np.zeros(len(v));bn=[z[ar,sel[0]],p[ar,sel[1]],z[ar,sel[2]],p[ar,sel[3]]]
 fe=[no,no,a[ar,sel[2]],g[ar,sel[3]]]
 name=['A','C','B','D'];d={}
 for j,l in [(1,0),(2,0),(3,0),(3,1),(3,2)]:
  tag=name[j]+name[l]
  d[tag]=diff(bn[j],bn[l],fe[j],fe[l],v,sel[l],sel[j])
 # exact difference of differences in the specified local objective
 d['interaction']=d['DC']-d['BA']
 assert np.allclose(d['DA'][:,:9],d['CA'][:,:9]+d['DC'][:,:9])
 return d
def sum0(i,part,reg,x):
 fb,ip=frameinfo(i);I=ip[reg];y={}
 for z,name in enumerate(cols):
  y[name]=pct(i,x[:,z].sum())if z<11 else int(x[:,z].sum())
 for name,h,size in [('first',reg==0,fb.sum()),('other',reg!=0,fb.sum()),('poc0',reg==0,fb[0]),('Is',I,fb[ip].sum()),('Bs',~I,fb[~ip].sum())]:
  for en,j in [('',0),('_e',1),('_f',2),('_r',3)]:y[name+en]=100*x[h,j].sum()/size
 return y
def pilot(i):
 z=[]
 for b in [0,1]:
  a,t,p=aligned(i,b)
  for k in [7,12,16,24]:
   for m in ['full','exit','one','soft','blend','bare','flat']:
    eq=pair(t,p,b,k,m)
    for name,val in eq.items():
     y=sum0(i,name,a[:,0],val)
     z.append(dict(i=i,b=b,rule=m,K=k,vs=name,**y))
 return z
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:u=sum(ex.map(pilot,ids('learn')+ids('select')),[])
 write('dev',u);r=average(u,'dev_mean',['b','rule','K','vs'],list(u[0])[5:])
 for g in ['learn','select']:
  for b in [1,0]:
   for k in [7,12,16,24]:
    print(g,b,k,[(t['vs'],*[round(float(t[y]),4)for y in ['raw','post','Is']])for t in r if t['split']==g and t['b']==b and t['K']==k and t['rule']=='full'and t['vs']in ['BA','DA','DC','interaction']])
